const OAUTH_PROVIDER_LABELS = {
  apple: "Apple", azure: "Microsoft", bitbucket: "Bitbucket", discord: "Discord",
  facebook: "Facebook", figma: "Figma", github: "GitHub", gitlab: "GitLab",
  google: "Google", kakao: "Kakao", keycloak: "Keycloak", linkedin_oidc: "LinkedIn",
  notion: "Notion", slack_oidc: "Slack", spotify: "Spotify", twitch: "Twitch",
  twitter: "X / Twitter", workos: "WorkOS", zoom: "Zoom",
};

export function createAuthController({ onSessionChange, onMessage }) {
  let client = null;
  let mode = "signin";
  let allowPassword = false;

  async function signInWithProvider(provider) {
    const { error } = await client.auth.signInWithOAuth({
      provider,
      options: { redirectTo: window.location.origin },
    });
    if (error) throw error;
  }

  function renderProviders(providers) {
    const section = document.querySelector("#oauth-provider-section");
    const container = document.querySelector("#oauth-provider-list");
    const supported = providers.filter((provider) => OAUTH_PROVIDER_LABELS[provider]);
    section.hidden = supported.length === 0;
    container.replaceChildren(...supported.map((provider) => {
      const button = document.createElement("button");
      button.className = "oauth-provider-button";
      button.type = "button";
      button.dataset.oauthProvider = provider;
      button.textContent = `Continue with ${OAUTH_PROVIDER_LABELS[provider]}`;
      button.addEventListener("click", async () => {
        onMessage("");
        container.querySelectorAll("button").forEach((item) => { item.disabled = true; });
        try {
          await signInWithProvider(provider);
        } catch (error) {
          onMessage(error.message);
          container.querySelectorAll("button").forEach((item) => { item.disabled = false; });
        }
      });
      return button;
    }));
  }

  function setMode(nextMode) {
    mode = nextMode;
    const creating = mode === "signup";
    document.querySelector("#auth-title").innerHTML = creating ? "Create your<br><em>account.</em>" : "Sign in to<br><em>your coach.</em>";
    document.querySelector("#auth-submit").textContent = creating ? "Create account" : "Sign in";
    document.querySelector("#auth-switch-label").textContent = creating ? "Already have an account?" : "New here?";
    document.querySelector("#auth-mode-toggle").textContent = creating ? "Sign in" : "Create an account";
    document.querySelector("#auth-password").autocomplete = creating ? "new-password" : "current-password";
    onMessage("");
  }

  async function submitCredentials(email, password) {
    const result = mode === "signup"
      ? await client.auth.signUp({ email, password, options: { emailRedirectTo: window.location.origin } })
      : await client.auth.signInWithPassword({ email, password });
    if (result.error) throw result.error;
    if (mode === "signup" && !result.data.session) {
      onMessage("Check your email to confirm your account, then sign in.");
    }
  }

  async function initialize() {
    const callbackError = new URLSearchParams(window.location.search).get("error_description");
    if (callbackError) onMessage(callbackError);
    const response = await fetch("/api/config");
    const config = await response.json();
    if (!response.ok) throw new Error(config.error || "Authentication is unavailable.");
    client = window.supabase.createClient(config.supabase_url, config.supabase_publishable_key);
    allowPassword = config.allow_password === true;
    document.querySelector("#auth-form").hidden = !allowPassword;
    document.querySelector("#auth-switch").hidden = !allowPassword;
    document.querySelector("#oauth-divider").hidden = !allowPassword;
    document.querySelector("#auth-submit").disabled = !allowPassword;
    renderProviders(config.oauth_providers || []);
    const { data: { session }, error } = await client.auth.getSession();
    if (error) throw error;
    if (session) {
      const { data: { user }, error: userError } = await client.auth.getUser(session.access_token);
      if (userError) {
        await client.auth.signOut();
        onSessionChange(null);
        onMessage("Your session expired. Sign in again.");
      } else {
        onSessionChange(session, user);
      }
    } else {
      onSessionChange(null);
    }
    client.auth.onAuthStateChange((_event, nextSession) => onSessionChange(nextSession));
  }

  async function signOut() {
    const { error } = await client.auth.signOut();
    if (error) throw error;
  }

  async function sessionCredentials() {
    if (!client) throw new Error("Sign in to continue");
    const { data: { session } } = await client.auth.getSession();
    if (!session) throw new Error("Your session has expired. Sign in again.");
    return { token: session.access_token, userId: session.user?.id };
  }

  function bind() {
    document.querySelector("#auth-mode-toggle").addEventListener("click", () => {
      setMode(mode === "signin" ? "signup" : "signin");
    });
    document.querySelector("#auth-form").addEventListener("submit", async (event) => {
      event.preventDefault();
      if (!allowPassword) return;
      const button = document.querySelector("#auth-submit");
      onMessage("");
      button.disabled = true;
      try {
        await submitCredentials(document.querySelector("#auth-email").value.trim(), document.querySelector("#auth-password").value);
      } catch (error) {
        onMessage(error.message);
      } finally {
        button.disabled = false;
      }
    });
    document.querySelector("#sign-out-button").addEventListener("click", async () => {
      try {
        await signOut();
      } catch (error) {
        onMessage(error.message);
      }
    });
  }

  return { sessionCredentials, bind, initialize };
}
