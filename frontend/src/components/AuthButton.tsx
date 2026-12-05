import { useTranslation } from "react-i18next";
import { login, logout, type User } from "../lib/auth";

const className =
  "rounded-xl border border-zinc-200 px-3 py-1.5 text-sm font-medium text-zinc-800 hover:bg-zinc-50 dark:border-zinc-800 dark:text-zinc-100 dark:hover:bg-zinc-900";

export function AuthButton({ user }: { user: User | null }) {
  const { t } = useTranslation();

  if (!user) {
    return (
      <button type="button" className={className} onClick={() => login()}>
        {t("auth.signIn")}
      </button>
    );
  }

  return (
    <>
      <span className="text-sm font-medium text-zinc-700 dark:text-zinc-200">{user.name}</span>
      <button type="button" className={className} onClick={() => logout()}>
        {t("auth.logout")}
      </button>
    </>
  );
}
