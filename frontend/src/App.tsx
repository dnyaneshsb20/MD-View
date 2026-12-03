import { useEffect, useState } from "react";
import { SiTata } from "react-icons/si";
import { BsFillFuelPumpFill } from "react-icons/bs";
import { FaChargingStation } from "react-icons/fa6";
import { API_BASE_URL } from "./config";

interface TataModel {
  model_id: number;
  model_name: string;
  segment_name: string;
  vehicle_type: string;
}

interface CompetitorModel {
  model_id: number | null;
  model_name: string;
  company_name: string | null;
  segment_name: string;
  vehicle_type: string;
  in_db: boolean;
}

interface PriceBucket {
  bucket_index: number;
  trim_name: string;
  min_price: number;
  max_price: number;
  label: string;
  variant_count: number;
  missing_hygiene: string[];
  over_specs: string[];
}

const GRID_COLS_BY_COUNT: Record<number, string> = {
  1: "lg:grid-cols-1",
  2: "lg:grid-cols-2",
  3: "lg:grid-cols-3",
  4: "lg:grid-cols-4",
};

function App() {
  const [vehicleType, setVehicleType] = useState<string>("ICE");
  const [models, setModels] = useState<TataModel[]>([]);
  const [selectedModelId, setSelectedModelId] = useState<string>("");
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  const [competitors, setCompetitors] = useState<CompetitorModel[]>([]);
  const [loadingCompetitors, setLoadingCompetitors] = useState<boolean>(false);
  const [competitorsError, setCompetitorsError] = useState<string | null>(null);

  const [priceBuckets, setPriceBuckets] = useState<PriceBucket[]>([]);
  const [loadingBuckets, setLoadingBuckets] = useState<boolean>(false);
  const [bucketsError, setBucketsError] = useState<string | null>(null);

  useEffect(() => {
    const controller = new AbortController();
    setLoading(true);
    setError(null);
    setSelectedModelId("");
    setCompetitors([]);
    setCompetitorsError(null);
    setPriceBuckets([]);
    setBucketsError(null);

    fetch(`${API_BASE_URL}/tata-models`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ vehicle_type: vehicleType }),
      signal: controller.signal,
    })
      .then((res) => {
        if (!res.ok) {
          throw new Error(`Failed to load models (${res.status})`);
        }
        return res.json();
      })
      .then((data: TataModel[]) => {
        setModels(Array.isArray(data) ? data : []);
      })
      .catch((err: unknown) => {
        if (err instanceof DOMException && err.name === "AbortError") return;
        setError(err instanceof Error ? err.message : "Failed to load TATA models");
        setModels([]);
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setLoading(false);
        }
      });

    return () => controller.abort();
  }, [vehicleType]);

  const selectedModel = models.find(
    (m) => String(m.model_id) === selectedModelId
  );

  useEffect(() => {
    if (!selectedModel) {
      setCompetitors([]);
      setCompetitorsError(null);
      setPriceBuckets([]);
      setBucketsError(null);
      return;
    }

    const controller = new AbortController();
    const payload = JSON.stringify({
      model_name: selectedModel.model_name,
      vehicle_type: vehicleType,
    });

    setLoadingCompetitors(true);
    setCompetitorsError(null);
    setLoadingBuckets(true);
    setBucketsError(null);

    fetch(`${API_BASE_URL}/tata-competitors`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: payload,
      signal: controller.signal,
    })
      .then((res) => {
        if (!res.ok) {
          throw new Error(`Failed to load competitors (${res.status})`);
        }
        return res.json();
      })
      .then((data: CompetitorModel[]) => {
        setCompetitors(Array.isArray(data) ? data : []);
      })
      .catch((err: unknown) => {
        if (err instanceof DOMException && err.name === "AbortError") return;
        setCompetitorsError(
          err instanceof Error ? err.message : "Failed to load competitors"
        );
        setCompetitors([]);
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setLoadingCompetitors(false);
        }
      });

    fetch(`${API_BASE_URL}/tata-price-buckets`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: payload,
      signal: controller.signal,
    })
      .then((res) => {
        if (!res.ok) {
          throw new Error(`Failed to load price ranges (${res.status})`);
        }
        return res.json();
      })
      .then((data: PriceBucket[]) => {
        setPriceBuckets(Array.isArray(data) ? data : []);
      })
      .catch((err: unknown) => {
        if (err instanceof DOMException && err.name === "AbortError") return;
        setBucketsError(
          err instanceof Error ? err.message : "Failed to load price ranges"
        );
        setPriceBuckets([]);
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setLoadingBuckets(false);
        }
      });

    return () => controller.abort();
  }, [selectedModel, vehicleType]);

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      {/* FULL WIDTH TATA MOTORS HEADER */}
      <header className="w-full relative overflow-hidden bg-gradient-to-r from-blue-900 via-blue-800 to-blue-950 px-4 sm:px-6 lg:px-8 xl:px-10 py-3.5 shadow-lg">
        <div className="w-full mx-auto flex flex-col md:flex-row items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <SiTata className="text-4xl md:text-5xl text-white" />
            <div>
              <h1 className="text-2xl md:text-3xl font-extrabold text-white tracking-tight m-0">
                TATA MOTORS
              </h1>
              <p className="text-blue-200 text-xs md:text-sm m-0">
                Competitive Intelligence & Automotive Feature Trend Platform
              </p>
            </div>
          </div>

          {/* VEHICLE TYPE TOGGLE (ICE vs EV) */}
          <div className="bg-blue-950/60 p-1 rounded-xl flex items-center gap-1 border border-blue-700/50 shadow-inner">
            <button
              onClick={() => setVehicleType("ICE")}
              className={`px-4 py-2 rounded-lg font-bold text-xs md:text-sm transition-all duration-300 flex items-center gap-2 cursor-pointer ${
                vehicleType === "ICE"
                  ? "bg-gradient-to-r from-blue-600 to-blue-500 text-white shadow-md shadow-blue-500/30"
                  : "text-blue-200 hover:bg-blue-800/40 hover:text-white"
              }`}
            >
              <BsFillFuelPumpFill className="text-sm md:text-base" />
              ICE (Petrol/Diesel/CNG)
            </button>
            <button
              onClick={() => setVehicleType("EV")}
              className={`px-4 py-2 rounded-lg font-bold text-xs md:text-sm transition-all duration-300 flex items-center gap-2 cursor-pointer ${
                vehicleType === "EV"
                  ? "bg-gradient-to-r from-emerald-600 to-emerald-500 text-white shadow-md shadow-emerald-500/30"
                  : "text-blue-200 hover:bg-blue-800/40 hover:text-white"
              }`}
            >
              <FaChargingStation className="text-sm md:text-base" />
              EV (Electric)
            </button>
          </div>
        </div>
      </header>

      {/* MAIN CONTENT CONTAINER */}
      <main className="flex-1 w-full mx-auto px-4 sm:px-6 lg:px-8 xl:px-10 pt-4 pb-6 space-y-4">
        {/* FULL-WIDTH TATA MODEL DROPDOWN */}
        <section className="w-full rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
          <label
            htmlFor="tata-model-select"
            className="block text-xs font-semibold uppercase tracking-wider text-slate-500 mb-2"
          >
            Select TATA {vehicleType} Model
          </label>
          <select
            id="tata-model-select"
            value={selectedModelId}
            onChange={(e) => setSelectedModelId(e.target.value)}
            disabled={loading}
            className="w-full rounded-lg border border-slate-300 bg-white px-4 py-2.5 text-sm font-medium text-slate-800 shadow-xs focus:border-blue-600 focus:outline-none focus:ring-2 focus:ring-blue-500/20 disabled:bg-slate-100 disabled:text-slate-400 cursor-pointer"
          >
            <option value="">
              {loading
                ? `Loading TATA ${vehicleType} models...`
                : `-- Select a TATA ${vehicleType} car (${models.length}) --`}
            </option>
            {models.map((m) => (
              <option key={m.model_id} value={m.model_id}>
                {m.model_name}
                {m.segment_name ? ` (${m.segment_name})` : ""}
              </option>
            ))}
          </select>
          {error && (
            <p className="mt-2 text-xs font-medium text-red-600">{error}</p>
          )}
        </section>

        {/* MAIN TRIM COLUMNS (PRICE RANGE + TRIM NAME + VS COMPETITORS + RED/GREEN CARDS) */}
        {selectedModel && (
          <section className="w-full rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
            {loadingBuckets ? (
              <p className="text-sm text-slate-500">Loading price ranges...</p>
            ) : bucketsError ? (
              <p className="text-sm font-medium text-red-600">{bucketsError}</p>
            ) : priceBuckets.length === 0 ? (
              <p className="text-sm text-slate-500">
                No variant pricing found for {selectedModel.model_name}.
              </p>
            ) : (
              <div
                className={`w-full grid grid-cols-1 sm:grid-cols-2 ${
                  GRID_COLS_BY_COUNT[priceBuckets.length] ?? "lg:grid-cols-4"
                } gap-3`}
              >
                {priceBuckets.map((bucket) => (
                  <div key={bucket.bucket_index} className="flex flex-col gap-3">
                    {/* PRICE RANGE + MAIN VARIANT + VS COMPETITORS HEADER */}
                    <div className="flex flex-col px-1 pb-1.5 border-b border-slate-200">
                      <span className="text-xs font-medium text-slate-500">
                        {bucket.label}
                      </span>
                      <span className="text-base font-bold text-slate-900 leading-tight mt-0.5">
                        {bucket.trim_name}
                      </span>
                      {loadingCompetitors ? (
                        <span className="text-xs font-medium text-slate-500 mt-0.5">
                          Loading competitors...
                        </span>
                      ) : competitorsError ? (
                        <span className="text-xs font-medium text-red-600 mt-0.5">
                          {competitorsError}
                        </span>
                      ) : competitors.length > 0 ? (
                        <span className="text-xs font-medium text-slate-500 mt-0.5">
                          VS {competitors.map((c) => c.model_name).join(", ")}
                        </span>
                      ) : null}
                      {/* <span className="text-xs text-slate-400">
                        {bucket.variant_count}{" "}
                        {bucket.variant_count === 1 ? "variant" : "variants"}
                      </span> */}
                    </div>

                    {/* RED CARD */}
                    <div className="rounded-lg border border-red-200 bg-red-50/60 px-4 py-3 flex flex-col">
                      <h3 className="text-xs font-bold uppercase tracking-wider text-red-700">
                        Missing Hygiene
                      </h3>
                      {bucket.missing_hygiene.length > 0 && (
                        <ul className="mt-2 list-disc list-inside space-y-1 text-xs text-red-700">
                          {bucket.missing_hygiene.map((feat) => (
                            <li key={feat}>{feat}</li>
                          ))}
                        </ul>
                      )}
                    </div>

                    {/* GREEN CARD */}
                    <div className="rounded-lg border border-emerald-200 bg-emerald-50/60 px-4 py-3 flex flex-col">
                      <h3 className="text-xs font-bold uppercase tracking-wider text-emerald-700">
                        {selectedModel.model_name} Over-Specs
                      </h3>
                      {bucket.over_specs.length > 0 && (
                        <ul className="mt-2 list-disc list-inside space-y-1 text-xs text-emerald-700">
                          {bucket.over_specs.map((feat) => (
                            <li key={feat}>{feat}</li>
                          ))}
                        </ul>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </section>
        )}
      </main>
    </div>
  );
}

export default App;
