"""Provider names recognized by Supabase Auth and their display labels."""

OAUTH_PROVIDER_LABELS = {
    "apple": "Apple",
    "azure": "Microsoft",
    "bitbucket": "Bitbucket",
    "discord": "Discord",
    "facebook": "Facebook",
    "figma": "Figma",
    "github": "GitHub",
    "gitlab": "GitLab",
    "google": "Google",
    "kakao": "Kakao",
    "keycloak": "Keycloak",
    "linkedin_oidc": "LinkedIn",
    "notion": "Notion",
    "slack_oidc": "Slack",
    "spotify": "Spotify",
    "twitch": "Twitch",
    "twitter": "X / Twitter",
    "workos": "WorkOS",
    "zoom": "Zoom",
}


def configured_oauth_providers(value: str) -> list[str]:
    """Return configured built-in provider names in a stable order."""
    configured = {provider.strip().lower() for provider in value.split(",") if provider.strip()}
    return sorted(configured & OAUTH_PROVIDER_LABELS.keys())
