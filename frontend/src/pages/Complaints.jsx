function Complaints() {
  const complaints = [
    {
      id: "001",
      zone: "Sopocachi",
      status: "Pendiente"
    },
    {
      id: "002",
      zone: "Miraflores",
      status: "Resuelto"
    },
    {
      id: "003",
      zone: "Obrajes",
      status: "Pendiente"
    }
  ];

  return (
    <div className="page">

      <h1>Quejas QR</h1>

      <br />

      <div className="card">

        <table
          style={{
            width: "100%",
            borderCollapse: "collapse"
          }}
        >
          <thead>
            <tr>
              <th>ID</th>
              <th>Zona</th>
              <th>Estado</th>
            </tr>
          </thead>

          <tbody>
            {complaints.map((item) => (
              <tr key={item.id}>
                <td>{item.id}</td>
                <td>{item.zone}</td>
                <td>{item.status}</td>
              </tr>
            ))}
          </tbody>

        </table>

      </div>

    </div>
  );
}

export default Complaints;