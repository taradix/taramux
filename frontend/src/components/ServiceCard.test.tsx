import { describe, expect, it } from "vitest";
import { render, screen } from "@testing-library/react";
import { ServiceCard } from "./ServiceCard";

const mail = { id: "mail", href: "https://mail.taram.ca", groups: ["mail"] };

describe("ServiceCard", () => {
  it("disables Open and asks to sign in without access", () => {
    render(<ServiceCard service={mail} access="sign-in" />);
    expect(screen.getByRole("button", { name: "Open Mail" })).toBeDisabled();
    expect(screen.getByText("Sign in to access")).toBeInTheDocument();
  });

  it("keeps the domain link without access", () => {
    render(<ServiceCard service={mail} access="denied" />);
    expect(screen.getByRole("link", { name: "mail.taram.ca" })).toHaveAttribute("href", "https://mail.taram.ca");
  });
});
