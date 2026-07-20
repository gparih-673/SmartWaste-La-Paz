import MapComponent from "../components/MapContainer";

function MapPage() {
  return (
    <div className="page">

      <h1>Mapa Inteligente de La Paz</h1>

      <br />

      <div className="card">
        <MapComponent />
      </div>

    </div>
  );
}

export default MapPage;