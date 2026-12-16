
import os
import requests
import logging

from dotenv import load_dotenv

# -------------------------------
# 1. Configuration
# -------------------------------

load_dotenv()

TOKEN = os.getenv("GITHUB_TOKEN")
ORG = os.getenv("GITHUB_ORG")

BASE_URL = "https://api.github.com"

HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2026-03-10"
}

# Repositories to create
REPOSITORIES = [
    "terraform-automation",
    "python-devops",
    "kubernetes-projects"
]

# Branch protection configuration
BRANCH = "main"

# -------------------------------
# 2. Logging
# -------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


# -------------------------------
# 3. GitHub API request
# -------------------------------

def github_request(method, url, **kwargs):

    try:

        response = requests.request(
            method,
            url,
            headers=HEADERS,
            timeout=(5, 30),
            **kwargs
        )

        if response.status_code >= 400:

            logger.error(
                "GitHub API error: %s %s",
                response.status_code,
                response.text[:500]
            )

            response.raise_for_status()

        if response.status_code == 204:
            return None

        return response.json()

    except requests.exceptions.RequestException:

        logger.exception("GitHub API request failed")
        raise


# -------------------------------
# 4. Validate authentication
# -------------------------------

def validate_github():

    response = github_request(
        "GET",
        f"{BASE_URL}/user"
    )

    logger.info(
        "Authenticated user: %s",
        response["login"]
    )

    github_request(
        "GET",
        f"{BASE_URL}/orgs/{ORG}"
    )

    logger.info("Organization validated: %s", ORG)


# -------------------------------
# 5. Create repositories
# -------------------------------

def create_repository(repo_name):

    url = f"{BASE_URL}/repos/{ORG}/{repo_name}"

    # Check whether repository already exists
    response = requests.get(
        url,
        headers=HEADERS,
        timeout=(5, 30)
    )

    if response.status_code == 200:

        logger.info(
            "Repository already exists: %s",
            repo_name
        )

        return

    if response.status_code != 404:
        response.raise_for_status()

    payload = {
        "name": repo_name,
        "description": f"{repo_name} DevOps project",
        "private": True,
        "auto_init": True,
        "has_issues": True,
        "has_wiki": False,
        "allow_squash_merge": True,
        "allow_merge_commit": False,
        "allow_rebase_merge": False,
        "delete_branch_on_merge": True
    }

    github_request(
        "POST",
        f"{BASE_URL}/orgs/{ORG}/repos",
        json=payload
    )

    logger.info(
        "Repository created: %s",
        repo_name
    )


# -------------------------------
# 6. Enable branch protection
# -------------------------------

def enable_branch_protection(repo_name):

    url = (
        f"{BASE_URL}/repos/{ORG}/{repo_name}/"
        f"branches/{BRANCH}/protection"
    )

    payload = {

        # Mandatory CI/CD status checks
        "required_status_checks": {
            "strict": True,
            "contexts": [
                "Build",
                "Unit Tests"
            ]
        },

        # Apply protection to administrators
        "enforce_admins": True,

        # Pull request approval requirements
        "required_pull_request_reviews": {

            "required_approving_review_count": 2,

            "dismiss_stale_reviews": True,

            "require_code_owner_reviews": True,

            "require_last_push_approval": True
        },

        # No user/team bypass restrictions
        "restrictions": None,

        # Prevent merge commits
        "required_linear_history": True,

        # Prevent force push
        "allow_force_pushes": False,

        # Prevent branch deletion
        "allow_deletions": False,

        # Resolve all conversations before merging
        "required_conversation_resolution": True
    }

    github_request(
        "PUT",
        url,
        json=payload
    )

    logger.info(
        "Branch protection enabled: %s/%s",
        repo_name,
        BRANCH
    )


# -------------------------------
# 7. Verify branch protection
# -------------------------------

def verify_protection(repo_name):

    url = (
        f"{BASE_URL}/repos/{ORG}/{repo_name}/"
        f"branches/{BRANCH}/protection"
    )

    protection = github_request("GET", url)

    reviews = protection.get(
        "required_pull_request_reviews"
    )

    checks = protection.get(
        "required_status_checks"
    )

    if not reviews or not checks:
        raise RuntimeError(
            f"Branch protection incomplete: {repo_name}"
        )

    if reviews.get("required_approving_review_count") != 2:
        raise RuntimeError("Approval policy mismatch")

    if reviews.get("dismiss_stale_reviews") is not True:
        raise RuntimeError("Stale review policy mismatch")

    if not set(["Build", "Unit Tests"]).issubset(
        set(checks.get("contexts", []))
    ):
        raise RuntimeError("Required CI checks missing")

    logger.info(
        "Branch protection verified: %s",
        repo_name
    )


# -------------------------------
# 8. Main execution
# -------------------------------

def main():

    if not TOKEN or not ORG:
        raise ValueError(
            "GITHUB_TOKEN or GITHUB_ORG is missing"
        )

    try:

        # Step 1: Validate GitHub
        validate_github()

        # Step 2: Create repositories
        for repo in REPOSITORIES:
            create_repository(repo)

        # Step 3: Enable branch protection
        for repo in REPOSITORIES:
            enable_branch_protection(repo)

        # Step 4: Verify configuration
        for repo in REPOSITORIES:
            verify_protection(repo)

        logger.info(
            "GitHub automation completed successfully"
        )

    except Exception:

        logger.exception(
            "GitHub automation failed"
        )

        raise


if __name__ == "__main__":
    main()
