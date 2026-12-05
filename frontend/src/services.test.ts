import { describe, expect, it } from "vitest";
import { getAccess, type Service } from "./services";

const mail: Service = { id: "mail", href: "https://mail.taram.ca", groups: ["mail", "mail-admin"] };
const meteo: Service = { id: "meteo", href: "https://meteo.taram.ca" };

describe("getAccess", () => {
  it.each([
    [meteo, null, "open"],
    [mail, null, "sign-in"],
    [mail, ["grafana"], "denied"],
    [mail, ["mail-admin"], "open"],
  ] as const)("gives %o with groups %o the access %s", (service, groups, access) => {
    expect(getAccess(service, groups as string[] | null)).toBe(access);
  });
});
