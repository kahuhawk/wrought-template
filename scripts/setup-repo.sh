#!/usr/bin/env bash
# Applies every GitHub setting Wrought relies on (spec sections 8 and 8a) to one
# repository. A repository made from a template copies files, not settings, so run this
# once per new project, after .github/workflows/ci.yml is on main. Running it again is
# safe: it updates what is there instead of adding a second copy.
#
# On a private repository GitHub may refuse some settings, depending on your plan. Each
# one is tried; those GitHub refuses are skipped and listed at the end. On a public
# repository every setting is available, so there any failure stops the script.
#
# Usage:   scripts/setup-repo.sh <owner>/<repository>
# Needs:   gh, signed in as an administrator of that repository.
# Exit status: 0 = everything applied; 3 = finished, but GitHub refused the settings
#              listed; anything else = stopped by an error.
set -euo pipefail

if [[ $# -ne 1 || ! "$1" =~ ^[A-Za-z0-9._-]+/[A-Za-z0-9._-]+$ ]]; then
    echo "usage: scripts/setup-repo.sh <owner>/<repository>" >&2
    exit 2
fi
REPO="$1"
API="repos/$REPO"

step() { echo "==> $*"; }

# send METHOD PATH: sends the JSON on standard input to GitHub.
send() { gh api --silent --method "$1" "$2" --input -; }

# What it takes to get a refused setting, for the list at the end.
PRO_OR_PUBLIC="GitHub Pro (or a paid organization plan), or making the repository public"
PUBLIC="making the repository public"

NOT_APPLIED=()

# try REMEDY DESCRIPTION COMMAND...: runs the command, which gets this function's
# standard input. If GitHub refuses it because the repository is private, notes that and
# carries on; any other failure stops the script.
try() {
    local remedy="$1" description="$2" error
    shift 2
    step "$description"
    if error="$("$@" 2>&1 >/dev/null)"; then
        return
    fi
    # 403, 404 and 422 are how GitHub says "not available here" (gh shows some 422s as
    # "Validation Failed"). A sign-in that lacks a permission, or too many requests, also
    # gives 403, but is not about the plan.
    if [[ "$PRIVATE" != "true" || ! "$error" =~ \((HTTP\ (403|404|422)|Validation\ Failed)\) \
        || "$error" =~ (not\ accessible\ by|rate\ limit|admin\ rights) ]]; then
        echo "error: $description" >&2
        echo "       $error" >&2
        exit 1
    fi
    echo "    skipped: GitHub refused this"
    NOT_APPLIED+=("  - $description
      GitHub's answer: ${error#gh: }
      Needs: $remedy")
}

# save_ruleset NAME: creates the ruleset given as JSON on standard input, or updates the
# existing one with the same name.
save_ruleset() {
    local id
    id="$(gh api --paginate "$API/rulesets?includes_parents=false" \
        --jq ".[] | select(.name == \"$1\") | .id")" || return
    if [[ -z "$id" ]]; then
        send POST "$API/rulesets"
    else
        send PUT "$API/rulesets/$id"
    fi
}

ruleset() { try "$PRO_OR_PUBLIC" "Ruleset '$1'" save_ruleset "$1"; }

if [[ "$(gh api "$API" --jq .permissions.admin)" != "true" ]]; then
    echo "error: you are not an administrator of $REPO." >&2
    exit 1
fi
PRIVATE="$(gh api "$API" --jq .private)"

# --- Merging -----------------------------------------------------------------------

step "Merging: squash only, titled from the PR title, message from the PR description"
send PATCH "$API" <<'JSON'
{
  "allow_squash_merge": true,
  "allow_merge_commit": false,
  "allow_rebase_merge": false,
  "squash_merge_commit_title": "PR_TITLE",
  "squash_merge_commit_message": "PR_BODY"
}
JSON

# --- Rulesets ----------------------------------------------------------------------

# The "context" names must match the job names in .github/workflows/ci.yml exactly.
# 15368 is GitHub Actions itself: a check of the same name from elsewhere won't count.
# The empty bypass list is deliberate: nobody skips the gates, the owner included.
ruleset "main" <<'JSON'
{
  "name": "main",
  "target": "branch",
  "enforcement": "active",
  "bypass_actors": [],
  "conditions": { "ref_name": { "include": ["refs/heads/main"], "exclude": [] } },
  "rules": [
    { "type": "deletion" },
    { "type": "non_fast_forward" },
    { "type": "required_signatures" },
    {
      "type": "pull_request",
      "parameters": {
        "required_approving_review_count": 0,
        "dismiss_stale_reviews_on_push": false,
        "require_code_owner_review": false,
        "require_last_push_approval": false,
        "required_review_thread_resolution": false,
        "allowed_merge_methods": ["squash"]
      }
    },
    {
      "type": "required_status_checks",
      "parameters": {
        "strict_required_status_checks_policy": true,
        "required_status_checks": [
          { "context": "fmt", "integration_id": 15368 },
          { "context": "supply-chain", "integration_id": 15368 },
          { "context": "docs", "integration_id": 15368 },
          { "context": "lint-and-test (windows-2025)", "integration_id": 15368 },
          { "context": "lint-and-test (ubuntu-24.04)", "integration_id": 15368 },
          { "context": "lint-and-test (ubuntu-26.04)", "integration_id": 15368 }
        ]
      }
    }
  ]
}
JSON

# Version tags need two rulesets, because a bypass applies to a whole ruleset. Only
# administrators (role 5) may create a v* tag...
ruleset "version tags: creation" <<'JSON'
{
  "name": "version tags: creation",
  "target": "tag",
  "enforcement": "active",
  "bypass_actors": [
    { "actor_id": 5, "actor_type": "RepositoryRole", "bypass_mode": "always" }
  ],
  "conditions": { "ref_name": { "include": ["refs/tags/v*"], "exclude": [] } },
  "rules": [{ "type": "creation" }]
}
JSON

# ...and once it exists, nobody may move or delete it.
ruleset "version tags: no changes" <<'JSON'
{
  "name": "version tags: no changes",
  "target": "tag",
  "enforcement": "active",
  "bypass_actors": [],
  "conditions": { "ref_name": { "include": ["refs/tags/v*"], "exclude": [] } },
  "rules": [{ "type": "update" }, { "type": "deletion" }, { "type": "non_fast_forward" }]
}
JSON

# --- Actions -----------------------------------------------------------------------

step "Actions: refuse any action not pinned to a full commit SHA"
# Keeps the existing choice of which actions are allowed; a new repository allows all.
allowed="$(gh api "$API/actions/permissions" --jq '.allowed_actions // "all"')"
send PUT "$API/actions/permissions" <<JSON
{ "enabled": true, "allowed_actions": "$allowed", "sha_pinning_required": true }
JSON

step "Actions: read-only by default; may not create or approve pull requests"
send PUT "$API/actions/permissions/workflow" <<'JSON'
{ "default_workflow_permissions": "read", "can_approve_pull_request_reviews": false }
JSON

try "$PUBLIC" "Actions: pull requests from outside contributors' forks wait for approval to run" \
    send PUT "$API/actions/permissions/fork-pr-contributor-approval" <<'JSON'
{ "approval_policy": "all_external_contributors" }
JSON

# --- Code security -----------------------------------------------------------------

step "Security: Dependabot alerts and security updates"
gh api --silent --method PUT "$API/vulnerability-alerts"
gh api --silent --method PUT "$API/automated-security-fixes"

try "$PUBLIC" "Security: secret scanning and push protection" \
    send PATCH "$API" <<'JSON'
{
  "security_and_analysis": {
    "secret_scanning": { "status": "enabled" },
    "secret_scanning_push_protection": { "status": "enabled" }
  }
}
JSON

try "$PUBLIC" "Security: private vulnerability reporting" \
    gh api --silent --method PUT "$API/private-vulnerability-reporting"

# --- The "release" environment -----------------------------------------------------

# Release and signing secrets will live here, where only a v* tag can reach them.
POLICIES="$API/environments/release/deployment-branch-policies"

protect_release_environment() {
    local custom allowed
    custom="$(gh api "$API/environments" \
        --jq '.environments[] | select(.name == "release") | .deployment_branch_policy.custom_branch_policies')" || return
    if [[ "$custom" != "true" ]]; then
        send PUT "$API/environments/release" <<'JSON' || return
{ "deployment_branch_policy": { "protected_branches": false, "custom_branch_policies": true } }
JSON
    fi
    allowed="$(gh api "$POLICIES" \
        --jq '.branch_policies[] | select(.name == "v*" and .type == "tag") | .id')" || return
    if [[ -z "$allowed" ]]; then
        send POST "$POLICIES" <<'JSON'
{ "name": "v*", "type": "tag" }
JSON
    fi
}

refused_before="${#NOT_APPLIED[@]}"
try "$PRO_OR_PUBLIC" "Environment 'release': only v* tags may use it" protect_release_environment

# Anything else allowed in would defeat the restriction. Report it rather than delete
# something somebody added on purpose.
extra=""
if [[ "${#NOT_APPLIED[@]}" -eq "$refused_before" ]]; then
    extra="$(gh api --paginate "$POLICIES" \
        --jq '.branch_policies[] | select((.name == "v*" and .type == "tag") | not) | "\(.type) \(.name)"')"
fi
if [[ -n "$extra" ]]; then
    echo "error: the 'release' environment also allows the following. Remove them in" >&2
    echo "       Settings > Environments > release, then run this script again:" >&2
    echo "$extra" >&2
    exit 1
fi

if [[ "${#NOT_APPLIED[@]}" -gt 0 ]]; then
    echo
    echo "Finished, but $REPO is private and GitHub refused these settings, so they are NOT enforced:"
    printf '%s\n' "${NOT_APPLIED[@]}"
    exit 3
fi

echo "All settings applied to $REPO."
