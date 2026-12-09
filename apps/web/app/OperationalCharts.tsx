"use client";

import { useEffect, useRef } from "react";
import * as echarts from "echarts";

type ChartProps = {
  alerts: Array<{ nivel: string }>;
  inventory: Array<{ stock_actual: number }>;
  predictions: Array<{ nivel: string; probabilidad: number }>;
};

type SimpleChartProps =
  | { title: string; eyebrow: string; kind: "inventory"; items: Array<{ label: string; value: number }> }
  | { title: string; eyebrow: string; kind: "history"; items: Array<{ label: string; value: number }> }
  | { title: string; eyebrow: string; kind: "sync"; items: Array<{ label: string; value: number }> }
  | { title: string; eyebrow: string; kind: "prediction"; items: Array<{ label: string; value: number }> };

export function SimpleOperationalChart({ title, eyebrow, kind, items }: SimpleChartProps) {
  const chartRef = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (!chartRef.current) return;
    const chart = echarts.init(chartRef.current, undefined, { renderer: "svg" });
    chart.setOption({
      aria: { enabled: true },
      grid: { left: 52, right: 18, top: 18, bottom: 42 },
      tooltip: {
        trigger: "axis",
        valueFormatter: (value: number) => kind === "prediction" ? `${value}%` : `${value} units`,
      },
      xAxis: { type: "category", data: items.map((item) => item.label), axisLabel: { interval: 0, rotate: items.length > 5 ? 28 : 0 } },
      yAxis: {
        type: "value",
        min: 0,
        max: kind === "prediction" ? 100 : undefined,
        axisLabel: { formatter: kind === "prediction" ? "{value}%" : "{value}" },
      },
      series: [{
        type: kind === "history" || kind === "prediction" ? "line" : "bar",
        smooth: kind === "history" || kind === "prediction",
        symbol: "circle",
        symbolSize: kind === "prediction" ? 9 : 6,
        lineStyle: { width: kind === "prediction" ? 3 : 2 },
        itemStyle: { color: kind === "sync" ? "#487c78" : kind === "history" ? "#b05e38" : kind === "prediction" ? "#bd302b" : "#456b8c" },
        areaStyle: kind === "history" || kind === "prediction" ? { opacity: 0.12 } : undefined,
        markLine: kind === "prediction" ? {
          silent: true,
          symbol: "none",
          data: [{ yAxis: 50, label: { formatter: "Umbral del 50%" } }],
          lineStyle: { color: "#d48420", type: "dashed" },
        } : undefined,
        data: items.map((item) => item.value),
      }],
    });
    const resize = () => chart.resize();
    window.addEventListener("resize", resize);
    return () => { window.removeEventListener("resize", resize); chart.dispose(); };
  }, [items, kind]);
  return (
    <article className="chart-card">
      <div className="chart-card__heading">
        <div><p className="eyebrow">{eyebrow}</p><h3>{title}</h3></div>
        <span>{items.length} puntos</span>
      </div>
      <div className="chart chart--simple" ref={chartRef} role="img" aria-label={title} />
    </article>
  );
}

export function OperationalCharts({ alerts, inventory, predictions }: ChartProps) {
  const alertsRef = useRef<HTMLDivElement>(null);
  const riskRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!alertsRef.current || !riskRef.current) return;
    const alertChart = echarts.init(alertsRef.current, undefined, { renderer: "svg" });
    const riskChart = echarts.init(riskRef.current, undefined, { renderer: "svg" });
    const colors = { CRITICA: "#bd302b", MEDIA: "#d48420", BAJA: "#2d7a50", INDETERMINADO: "#69727d" };
    const counts = ["CRITICA", "MEDIA", "BAJA", "INDETERMINADO"].map((level) => ({
      name: { CRITICA: "Crítico", MEDIA: "Medio", BAJA: "Bajo", INDETERMINADO: "Indeterminado" }[level],
      value: alerts.filter((alert) => alert.nivel === level).length,
      itemStyle: { color: colors[level as keyof typeof colors] },
    }));
    alertChart.setOption({
      aria: { enabled: true },
      tooltip: { trigger: "item" },
      legend: { bottom: 0, icon: "circle" },
      series: [{ type: "pie", radius: ["46%", "72%"], center: ["50%", "45%"], label: { formatter: "{b}\n{c}" }, data: counts }],
    });

    const riskBuckets = ["CRITICA", "MEDIA", "BAJA", "INDETERMINADO"];
    const probabilities = riskBuckets.map((level) => {
      const items = predictions.filter((prediction) => prediction.nivel === level);
      return items.length ? Math.round((items.reduce((sum, item) => sum + item.probabilidad, 0) / items.length) * 100) : 0;
    });
    riskChart.setOption({
      aria: { enabled: true },
      grid: { left: 44, right: 18, top: 18, bottom: 34 },
      tooltip: { trigger: "axis", valueFormatter: (value: number) => `${value}%` },
      xAxis: { type: "category", data: ["Crítico", "Medio", "Bajo", "Indeterminado"], axisLabel: { interval: 0 } },
      yAxis: { type: "value", max: 100, axisLabel: { formatter: "{value}%" } },
      series: [{ name: "Probabilidad media", type: "bar", barWidth: "48%", data: probabilities.map((value, index) => ({ value, itemStyle: { color: Object.values(colors)[index] } })) }],
    });

    const resize = () => {
      alertChart.resize();
      riskChart.resize();
    };
    window.addEventListener("resize", resize);
    return () => {
      window.removeEventListener("resize", resize);
      alertChart.dispose();
      riskChart.dispose();
    };
  }, [alerts, inventory, predictions]);

  return (
    <div className="charts-grid" aria-label="Visualizaciones operativas">
      <article className="chart-card">
        <div className="chart-card__heading">
          <div><p className="eyebrow">Distribución actual</p><h3>Alertas por nivel</h3></div>
          <span>{alerts.length} activas</span>
        </div>
        <div className="chart" ref={alertsRef} role="img" aria-label="Active alerts by risk level" />
      </article>
      <article className="chart-card">
        <div className="chart-card__heading">
          <div><p className="eyebrow">Señal disponible</p><h3>Probabilidad media por nivel</h3></div>
          <span>{inventory.length} registros</span>
        </div>
        <div className="chart" ref={riskRef} role="img" aria-label="Average risk probability by level" />
      </article>
    </div>
  );
}
