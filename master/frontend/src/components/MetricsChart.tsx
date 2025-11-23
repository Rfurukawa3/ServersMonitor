import React from "react";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";
import { format } from "date-fns";

interface MetricsChartProps {
  title: string;
  data: Record<string, string | number>[];
  series: Array<{
    key: string;
    name: string;
    color: string;
  }>;
  yAxisLabel?: string;
  formatTimestamp?: (timestamp: string) => string;
}

export const MetricsChart: React.FC<MetricsChartProps> = ({
  title,
  data,
  series,
  yAxisLabel = "%",
  formatTimestamp = (ts) => format(new Date(ts), "HH:mm"),
}) => {
  return (
    <div className="bg-gray-800 rounded-xl border border-gray-700 shadow-lg p-5">
      <h3 className="text-lg font-bold text-white mb-4">{title}</h3>
      <div className="h-[300px] w-full">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={data}>
            <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
            <XAxis
              dataKey="timestamp"
              stroke="#9CA3AF"
              tickFormatter={formatTimestamp}
              tick={{ fontSize: 12 }}
            />
            <YAxis
              stroke="#9CA3AF"
              tick={{ fontSize: 12 }}
              label={{
                value: yAxisLabel,
                angle: -90,
                position: "insideLeft",
                fill: "#9CA3AF",
              }}
            />
            <Tooltip
              contentStyle={{
                backgroundColor: "#1F2937",
                borderColor: "#374151",
                color: "#F3F4F6",
              }}
              labelFormatter={(label) =>
                format(new Date(label), "yyyy-MM-dd HH:mm:ss")
              }
            />
            <Legend wrapperStyle={{ paddingTop: "10px" }} />
            {series.map((s) => (
              <Line
                key={s.key}
                type="monotone"
                dataKey={s.key}
                name={s.name}
                stroke={s.color}
                strokeWidth={2}
                dot={false}
                activeDot={{ r: 6 }}
                isAnimationActive={false}
              />
            ))}
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};
