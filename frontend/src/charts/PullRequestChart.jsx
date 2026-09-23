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

function PullRequestChart({ pullRequests }) {
  const data = [
    {
      name: "Pull Requests",
      Open: pullRequests?.open_pull_requests ?? 0,
      Closed: pullRequests?.closed_pull_requests ?? 0,
    },
  ];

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

            <Tooltip />

            <Legend />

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