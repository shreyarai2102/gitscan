import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";

const data = [
  {
    name: "Pull Requests",
    Open: 6,
    Closed: 9,
  },
];

function PullRequestChart() {
  return (
    <section className="pull-request-chart-section">
      <h2>Pull Request Status</h2>

      <div className="chart-container">
        <ResponsiveContainer width="100%" height={300}>
          <BarChart
            data={data}
            margin={{
              top: 20,
              right: 20,
              left: 0,
              bottom: 10,
            }}
          >
            <CartesianGrid
              strokeDasharray="3 3"
              stroke="#475569"
              vertical={false}
            />

            <XAxis
              dataKey="name"
              stroke="#94a3b8"
              tick={{ fill: "#94a3b8" }}
            />

            <YAxis
              stroke="#94a3b8"
              tick={{ fill: "#94a3b8" }}
            />

            <Tooltip
              cursor={{
                fill: "#334155",
                opacity: 0.25,
              }}
              contentStyle={{
                backgroundColor: "#111827",
                border: "1px solid #8b5cf6",
                borderRadius: "10px",
                color: "#f8fafc",
                boxShadow: "0 8px 20px rgba(0, 0, 0, 0.35)",
              }}
              labelStyle={{
                color: "#f8fafc",
                fontWeight: "700",
              }}
              itemStyle={{
                color: "#67e8f9",
              }}
            />

            <Legend
              wrapperStyle={{
                paddingTop: "12px",
                color: "#cbd5e1",
              }}
              formatter={(value) => (
                <span
                  style={{
                    color:
                      value === "Open"
                        ? "#a78bfa"
                        : "#67e8f9",
                    fontWeight: "600",
                    marginLeft: "4px",
                  }}
                >
                  {value}
                </span>
              )}
            />

            <Bar
              dataKey="Open"
              fill="#8b5cf6"
              radius={[8, 8, 0, 0]}
              barSize={70}
            />

            <Bar
              dataKey="Closed"
              fill="#22d3ee"
              radius={[8, 8, 0, 0]}
              barSize={70}
            />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </section>
  );
}

export default PullRequestChart;