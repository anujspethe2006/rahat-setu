import { useEffect, useState } from "react";
import { api, getToken, setToken } from "./api";
import { HelperFlow } from "./components/HelperFlow";
import { LandingPage } from "./components/LandingPage";
import { RoleWorkspace } from "./components/RoleDashboards";
import { RoleLogin } from "./components/RoleLogin";
import type { UserClaims } from "./types";

type RouteMode = "landing" | "helper" | "login" | "workspace";

export default function App() {
  const [route, setRoute] = useState<RouteMode>("landing");
  const [user, setUser] = useState<UserClaims | null>(null);

  useEffect(() => {
    window.scrollTo({ top: 0, left: 0, behavior: "auto" });
  }, [route]);

  useEffect(() => {
    if (getToken()) {
      api.me()
        .then((r) => { setUser(r.user); setRoute("workspace"); })
        .catch(() => setToken(null));
    }
  }, []);

  if (route === "helper") {
    return <HelperFlow onBack={() => setRoute(user ? "workspace" : "landing")} />;
  }
  if (route === "login") {
    return (
      <RoleLogin
        onBack={() => setRoute("landing")}
        onOpenHelper={() => setRoute("helper")}
        onAuthenticated={(u) => { setUser(u); setRoute("workspace"); }}
      />
    );
  }
  if (route === "workspace" && user) {
    return (
      <RoleWorkspace
        user={user}
        onOpenHelper={() => setRoute("helper")}
        onSignOut={() => { setToken(null); setUser(null); setRoute("landing"); }}
      />
    );
  }
  return <LandingPage onOpenHelper={() => setRoute("helper")} onOpenLogin={() => setRoute("login")} />;
}
