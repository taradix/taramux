export type Service = {
  id: string;
  href: string;
  code?: string;
  groups?: string[];
};

export type Access = "open" | "sign-in" | "denied";

export function getAccess(service: Service, groups: string[] | null): Access {
  if (!service.groups) return "open";
  if (!groups) return "sign-in";
  return service.groups.some((group) => groups.includes(group)) ? "open" : "denied";
}

export const services: Service[] = [
  {
    id: "chat",
    href: "https://chat.taram.ca",
    code: "https://github.com/taradix/tarachat",
  },
  {
    id: "lists",
    href: "https://lists.taram.ca",
    code: "https://github.com/taradix/taralists",
  },
  {
    id: "mail",
    href: "https://mail.taram.ca",
    code: "https://github.com/taradix/taramail",
    groups: ["mail", "mail-admin"],
  },
  {
    id: "meteo",
    href: "https://meteo.taram.ca",
    code: "https://github.com/taradix/tarameteo",
  },
  {
    id: "wiki",
    href: "https://wiki.taram.ca",
    code: "https://github.com/taradix/tarawiki",
  },
  {
    id: "status",
    href: "https://status.taram.ca",
    code: "https://github.com/taradix/taramonit",
  },
];
