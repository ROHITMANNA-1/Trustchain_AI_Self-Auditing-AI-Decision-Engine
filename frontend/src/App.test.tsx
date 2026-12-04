import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { LandingPage } from "./pages/LandingPage";

describe("TrustChain AI Frontend", () => {
  it("renders landing page headline and primary CTA", () => {
    render(
      <MemoryRouter>
        <LandingPage />
      </MemoryRouter>
    );
    expect(screen.getByText(/AI Decisions You Can Actually Trust\./i)).toBeDefined();
    expect(screen.getAllByText(/Explore Live Demo/i).length).toBeGreaterThan(0);
  });
});
