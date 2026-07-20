import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer
} from "recharts";

const data = [
  { mes: "Ene", quejas: 20 },
  { mes: "Feb", quejas: 35 },
  { mes: "Mar", quejas: 18 },
  { mes: "Abr", quejas: 42 },
  { mes: "May", quejas: 30 }
];

function ReportChart() {
  return (
    <div
      style={{
        width: "100%",
        height: 400
      }}
    >
      <ResponsiveContainer>
        <BarChart data={data}>
          <XAxis dataKey="mes" />
          <YAxis />
          <Tooltip />
          <Bar dataKey="quejas" />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

export default ReportChart;