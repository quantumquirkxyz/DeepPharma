import { InventoryPanel } from "./InventoryPanel";
import Link from "next/link";

export default function Home() {
  return (
    <>
      <header className="app-header">
        <div className="app-header__inner">
          <Link className="brand" href="/" aria-label="DeepPharma, inicio">
            DeepPharma <span>· Panel de alertas</span>
          </Link>
          <span className="role">CU-04 · Consulta y revisión</span>
        </div>
      </header>
      <main className="shell">
        <section className="page-intro">
          <p className="eyebrow">Gestión operativa de inventario</p>
          <h1>Panel de alertas</h1>
          <p className="lede">
            Consulta el inventario autorizado, revisa el riesgo operativo y
            registra transiciones auditables.
          </p>
        </section>
        <section aria-labelledby="inventory-title" className="inventory">
          <h2 id="inventory-title">Consulta y revisión</h2>
          <InventoryPanel />
        </section>
      </main>
    </>
  );
}
