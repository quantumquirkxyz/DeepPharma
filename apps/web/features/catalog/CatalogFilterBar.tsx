"use client";

import type { CatalogItem, DashboardFilters } from "../shared/types";

export type CatalogFilterBarProps = {
  filters: DashboardFilters;
  medicines: CatalogItem[];
  centers: CatalogItem[];
  onChange: (field: keyof DashboardFilters, value: string) => void;
  onSubmit: (event: React.FormEvent<HTMLFormElement>) => void;
  onClear: () => void;
};

export function CatalogFilterBar({
  filters,
  medicines,
  centers,
  onChange,
  onSubmit,
  onClear,
}: CatalogFilterBarProps) {
  return (
    <form className="inventory-filters" onSubmit={onSubmit}>
      <fieldset>
        <legend>Filtros de consulta</legend>
        <label>
          Medicamento
          <select
            value={filters.medicineId}
            onChange={(event) => onChange("medicineId", event.target.value)}
          >
            <option value="">Todos</option>
            {medicines.map((item) => (
              <option key={item.id} value={item.id}>
                {item.nombre}
              </option>
            ))}
          </select>
        </label>
        <label>
          Centro de salud
          <select
            value={filters.centerId}
            onChange={(event) => onChange("centerId", event.target.value)}
          >
            <option value="">Todos</option>
            {centers.map((item) => (
              <option key={item.id} value={item.id}>
                {item.nombre}
              </option>
            ))}
          </select>
        </label>
        <label>
          Periodo
          <input
            value={filters.period}
            onChange={(event) => onChange("period", event.target.value)}
          />
        </label>
        <label>
          Fecha de actualización
          <input
            type="date"
            value={filters.date}
            onChange={(event) => onChange("date", event.target.value)}
          />
        </label>
        <label>
          Vigencia
          <select
            value={filters.inventoryState}
            onChange={(event) => onChange("inventoryState", event.target.value)}
          >
            <option value="">Todos</option>
            <option value="ACTUAL">Vigente</option>
            <option value="DESACTUALIZADO">Desactualizado</option>
          </select>
        </label>
        <label>
          Nivel de riesgo
          <select
            value={filters.level}
            onChange={(event) => onChange("level", event.target.value)}
          >
            <option value="">Todos</option>
            <option value="CRITICA">Crítica</option>
            <option value="MEDIA">Media</option>
            <option value="BAJA">Baja</option>
            <option value="INDETERMINADO">Indeterminado</option>
          </select>
        </label>
        <label>
          Estado de alerta
          <select
            value={filters.alertState}
            onChange={(event) => onChange("alertState", event.target.value)}
          >
            <option value="">Todos</option>
            <option value="NUEVA">Nueva</option>
            <option value="RECONOCIDA">Reconocida</option>
            <option value="EN_REVISION">En revisión</option>
            <option value="RESUELTA">Resuelta</option>
            <option value="DESCARTADA">Descartada</option>
          </select>
        </label>
      </fieldset>
      <div className="filter-actions">
        <button type="submit">Consultar</button>
        <button className="button-secondary" type="button" onClick={onClear}>
          Limpiar filtros
        </button>
      </div>
    </form>
  );
}
