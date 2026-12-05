import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { getAccess, services } from "./services";
import { ServiceCard } from "./components/ServiceCard";
import { LanguageToggle } from "./components/LanguageToggle";
import { AuthButton } from "./components/AuthButton";
import { initAuth, type User } from "./lib/auth";
import backgroundImage from "./assets/taram.jpeg";

export default function App() {
  const { t } = useTranslation();
  const [user, setUser] = useState<User | null>(null);

  useEffect(() => {
    initAuth().then(setUser).catch(console.error);
  }, []);

  return (
    <div
      className="min-h-screen bg-zinc-50 text-zinc-900 dark:bg-black dark:text-zinc-100 bg-cover bg-center bg-fixed"
      style={{ backgroundImage: `url(${backgroundImage})` }}
    >
      <header className="mx-auto max-w-6xl px-6 pt-14">
        <div className="rounded-3xl border border-zinc-200 bg-white p-8 shadow-sm dark:border-zinc-800 dark:bg-zinc-950">
          <div className="flex items-start justify-between gap-4">
            <div>
              <h1 className="text-3xl font-bold tracking-tight">{t("header.title")}</h1>
              <p className="mt-2 max-w-2xl text-zinc-600 dark:text-zinc-300">
                {t("header.description")}
              </p>
            </div>
            <div className="flex items-center gap-2">
              <AuthButton user={user} />
              <LanguageToggle />
            </div>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-6 py-10">
        <div className="mb-6 flex items-end justify-between gap-4">
          <h2 className="text-xl font-semibold tracking-tight text-white">{t("services.heading")}</h2>
          <p className="text-sm text-white">
            {t("services.count", { count: services.length })}
          </p>
        </div>

        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3">
          {services.map((s) => (
            <ServiceCard key={s.id} service={s} access={getAccess(s, user?.groups ?? null)} />
          ))}
        </div>

        <footer className="mt-12 pb-10 text-sm text-zinc-500 dark:text-zinc-400">
          <div className="flex flex-wrap items-center gap-x-3 gap-y-2">
            <span>{t("footer.copyright", { year: new Date().getFullYear() })}</span>
          </div>
        </footer>
      </main>
    </div>
  );
}
