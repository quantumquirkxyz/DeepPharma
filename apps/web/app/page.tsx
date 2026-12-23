import { InventoryPanel } from "./InventoryPanel";
import Link from "next/link";

export default function Home() {
  return (
    <>
      <header className="app-header" style={{ minHeight: "3.5rem" }}>
        <div
          className="app-header__inner"
          style={{ minHeight: "3.5rem", gap: "var(--space-16)", flexWrap: "wrap" }}
        >
          <Link className="brand" href="/" aria-label="DeepPharma, inicio">
            DeepPharma <span>· Panel de alertas</span>
          </Link>
          <span
            className="role"
            style={{
              border: "1px solid rgb(255 255 255 / 24%)",
              borderRadius: "var(--radius-pill)",
              padding: "var(--space-4) var(--space-12)",
              whiteSpace: "nowrap",
            }}
          >
            CU-04 · Consulta y revisión
          </span>
        </div>
      </header>
      <main className="shell" style={{ paddingTop: "var(--space-32)" }}>
        <section className="page-intro" style={{ marginBottom: "var(--space-32)" }}>
          <p className="eyebrow">Gestión operativa de inventario</p>
          <h1 style={{ fontSize: "var(--font-size-2xl)", marginBottom: "var(--space-8)" }}>
            Panel de alertas
          </h1>
          <p className="lede">
            Consulta el inventario autorizado, revisa el riesgo operativo y
            registra transiciones auditables.
          </p>
        </section>
        <section
          aria-labelledby="inventory-title"
          className="inventory"
          style={{ boxShadow: "var(--shadow-1)" }}
        >
          <h2 id="inventory-title" style={{ marginBottom: "var(--space-16)" }}>
            Consulta y revisión
          </h2>
          <InventoryPanel />
        </section>
      </main>
    </>
  );
}
