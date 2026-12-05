import { describe, expect, it } from "vitest";
import { render, screen } from "@testing-library/react";
import i18n from "../i18n";
import { LanguageToggle } from "./LanguageToggle";

describe("LanguageToggle", () => {
  it("offers French to regional English", async () => {
    await i18n.changeLanguage("en-US");
    render(<LanguageToggle />);
    expect(screen.getByRole("button", { name: "Toggle language" })).toHaveTextContent("FR");
  });
});
