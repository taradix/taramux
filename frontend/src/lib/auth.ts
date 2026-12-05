import Keycloak from "keycloak-js";

export type User = { name: string; groups: string[] };

const keycloak = new Keycloak({
  url: "https://id.taram.ca/auth",
  realm: "taram",
  clientId: "portal",
});

let initialized: Promise<User | null> | undefined;

// keycloak-js can only be initialized once, and StrictMode runs effects twice.
export const initAuth = () => (initialized ??= init());

async function init(): Promise<User | null> {
  const authenticated = await keycloak.init({
    onLoad: "check-sso",
    silentCheckSsoRedirectUri: `${window.location.origin}/silent-check-sso.html`,
    pkceMethod: "S256",
    checkLoginIframe: false,
  });
  if (!authenticated) return null;
  const token = keycloak.idTokenParsed ?? {};
  return { name: token.name ?? token.email ?? "", groups: (token.groups as string[] | undefined) ?? [] };
}

export const login = () => keycloak.login();
export const logout = () => keycloak.logout({ redirectUri: `${window.location.origin}/` });
