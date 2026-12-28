import { pointsOf } from "@harbour/client";
import { at, shown, type Turn } from "@harbour/port";
import { init } from "echarts";
import { type ReactNode, useEffect, useRef } from "react";

/** Of the tables, until the gauge at the pier has its line. */
const turns: readonly Turn[] = [
  { at: at("Mon 00:20"), height: 0.6 },
  { at: at("Mon 06:32"), height: 4.4 },
  { at: at("Mon 12:44"), height: 0.8 },
  { at: at("Mon 18:56"), height: 4.6 },
  { at: at("Tue 01:08"), height: 0.5 },
];

export const Tide = (): ReactNode => {
  const place = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (place.current === null) return undefined;
    const chart = init(place.current);
    chart.setOption({
      xAxis: { type: "value", min: "dataMin", max: "dataMax", axisLabel: { formatter: shown } },
      yAxis: { type: "value", name: "m" },
      series: [{ type: "line", showSymbol: false, data: pointsOf(turns, 10) }],
    });
    return () => chart.dispose();
  }, []);
  return (
    <section aria-label="Tide">
      <h2>The water today</h2>
      <div ref={place} className="chart" />
    </section>
  );
};
