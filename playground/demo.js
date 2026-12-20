// A made-up station and sky for the playground: the real card, fed by a
// pretend Home Assistant. Nothing is sent anywhere; every aircraft, flight
// and registration here is invented.

const DEVICE = "demo-station";
const STATION = { latitude: 52.09, longitude: 5.12 };
const RADIUS_KM = 10;
const TICK_MS = 2000;
// Beyond this an aircraft comes round again from the other side.
const EDGE_KM = 45;

// XX- is no country's prefix, so none of these is a real aircraft.
const FLEET = [
  {
    hex: "f0a101",
    flight: "DMO101",
    airline: "Demo Air",
    registration: "XX-DMA",
    aircraft_type: "A320",
    description: "Airbus A320",
    kind: "airline",
    altitude: 2400,
    speed: 150,
    track: 250,
    start: [3, 4],
  },
  {
    hex: "f0a102",
    flight: "DMO202",
    airline: "Demo Air",
    registration: "XX-DMB",
    aircraft_type: "B738",
    description: "Boeing 737-800",
    kind: "airline",
    altitude: 11000,
    speed: 380,
    track: 95,
    start: [-20, 6],
  },
  {
    hex: "f0a103",
    flight: "SKY33",
    airline: "Skyline Demo",
    registration: "XX-SKA",
    aircraft_type: "E190",
    description: "Embraer E190",
    kind: "airline",
    altitude: 24000,
    speed: 420,
    track: 160,
    start: [-12, 25],
  },
  // Flies circles over the station, so there is always one overhead.
  {
    hex: "f0a104",
    flight: "XXPAA",
    registration: "XX-PAA",
    aircraft_type: "P28A",
    description: "Piper PA-28-181 Archer",
    kind: "other",
    altitude: 1800,
    speed: 105,
    track: 40,
    start: [0, -1.2],
    orbit: 1.2,
  },
  {
    hex: "f0a105",
    flight: "XXHLA",
    registration: "XX-HLA",
    aircraft_type: "EC35",
    description: "Eurocopter EC135",
    kind: "helicopter",
    altitude: 900,
    speed: 110,
    track: 310,
    start: [8, -3],
  },
  {
    hex: "f0a106",
    flight: "DMO303",
    airline: "Demo Air",
    registration: "XX-DMC",
    aircraft_type: "A21N",
    description: "Airbus A321neo",
    kind: "airline",
    altitude: 36000,
    speed: 460,
    track: 280,
    start: [30, -10],
  },
  {
    hex: "f0a107",
    flight: "NAVY7",
    registration: "XX-MIL",
    aircraft_type: "C130",
    description: "Lockheed C-130 Hercules",
    kind: "military",
    military: true,
    altitude: 8000,
    speed: 280,
    track: 200,
    start: [5, 30],
  },
  {
    hex: "f0a108",
    flight: "SKY48",
    airline: "Skyline Demo",
    registration: "XX-SKB",
    aircraft_type: "B789",
    description: "Boeing 787-9",
    kind: "airline",
    altitude: 5200,
    speed: 230,
    track: 70,
    start: [-25, -15],
  },
];

// Real airports, so the radar has its usual landmarks.
const AIRPORTS = [
  ["AMS", 52.3086, 4.7639, true],
  ["RTM", 51.9569, 4.4372, false],
  ["EIN", 51.4501, 5.3745, true],
  ["LEY", 52.4603, 5.5272, false],
];

const KM_PER_DEG_LAT = 111.32;
const kmPerDegLon = () => KM_PER_DEG_LAT * Math.cos((STATION.latitude * Math.PI) / 180);
const KNOTS_TO_KMS = 1.852 / 3600;

function distanceKm([x, y]) {
  return Math.hypot(x, y);
}

function bearingOf([x, y]) {
  return ((Math.atan2(x, y) * 180) / Math.PI + 360) % 360;
}

class Sky {
  constructor() {
    // Positions in km east and north of the station.
    this.planes = FLEET.map((plane) => ({ ...plane, at: [...plane.start] }));
    this.trails = new Map();
  }

  // Speeds up time a little, so something happens while you watch.
  step(seconds) {
    for (const plane of this.planes) {
      const km = plane.speed * KNOTS_TO_KMS * seconds;
      if (plane.orbit) {
        // Clockwise round the station, heading along the circle.
        const angle = Math.atan2(plane.at[0], plane.at[1]) + km / plane.orbit;
        plane.at = [plane.orbit * Math.sin(angle), plane.orbit * Math.cos(angle)];
        plane.track = Math.round(((((angle * 180) / Math.PI + 90) % 360) + 360) % 360);
        this.trail(plane);
        continue;
      }
      const rad = (plane.track * Math.PI) / 180;
      plane.at = [plane.at[0] + km * Math.sin(rad), plane.at[1] + km * Math.cos(rad)];
      if (distanceKm(plane.at) > EDGE_KM) plane.at = [-plane.at[0] * 0.95, -plane.at[1] * 0.95];
      this.trail(plane);
    }
  }

  trail(plane) {
    const points = this.trails.get(plane.hex) || [];
    points.push(this.position(plane).concat([plane.altitude, Date.now() / 1000]));
    this.trails.set(plane.hex, points.slice(-60));
  }

  position(plane) {
    return [STATION.latitude + plane.at[1] / KM_PER_DEG_LAT, STATION.longitude + plane.at[0] / kmPerDegLon()];
  }

  // As the integration describes one aircraft, in feet, knots and km.
  describe(plane) {
    const distance = Math.round(distanceKm(plane.at) * 10) / 10;
    const [latitude, longitude] = this.position(plane);
    const { start, at, orbit, ...rest } = plane;
    return {
      ...rest,
      vertical_rate: 0,
      rssi: -12 - distance / 3,
      seen: 0.4,
      distance,
      bearing: Math.round(bearingOf(plane.at)),
      latitude,
      longitude,
    };
  }

  aircraft() {
    return this.planes.map((plane) => this.describe(plane)).sort((a, b) => a.distance - b.distance);
  }

  snapshot(units, first) {
    const sky = {
      latitude: STATION.latitude,
      longitude: STATION.longitude,
      radius: RADIUS_KM,
      units,
      aircraft: this.aircraft(),
      unplaced: 3,
      outline: null,
    };
    if (!first) return sky;
    return { ...sky, trails: Object.fromEntries(this.trails), airports: AIRPORTS };
  }
}

const PASSAGES = [
  {
    ago: 340,
    hex: "f0a101",
    flight: "DMO101",
    airline: "Demo Air",
    registration: "XX-DMA",
    aircraft_type: "A320",
    route: "AMS-LHR",
    altitude: 2600,
    distance: 0.6,
    duration: 140,
    peak_rssi: -4.1,
  },
  {
    ago: 245,
    hex: "f0a104",
    flight: "XXPAA",
    registration: "XX-PAA",
    aircraft_type: "P28A",
    altitude: 1500,
    distance: 0.3,
    duration: 260,
    peak_rssi: -2.8,
  },
  {
    ago: 130,
    hex: "f0a105",
    flight: "XXHLA",
    registration: "XX-HLA",
    aircraft_type: "EC35",
    altitude: 800,
    distance: 0.9,
    duration: 95,
    peak_rssi: -5.6,
  },
  {
    ago: 25,
    hex: "f0a108",
    flight: "SKY48",
    airline: "Skyline Demo",
    registration: "XX-SKB",
    aircraft_type: "B789",
    route: "AMS-JFK",
    altitude: 4800,
    distance: 1.4,
    duration: 75,
    peak_rssi: -7.9,
  },
];

// So many minutes ago, so the board always shows today's passages so far.
function minutesAgo(minutes) {
  return new Date(Date.now() - minutes * 60000).toISOString();
}

const KEYS = {
  overhead: ["sensor.demo_overhead_flight", "overhead_flight"],
  nearby: ["sensor.demo_aircraft_nearby", "aircraft_nearby"],
  received: ["sensor.demo_aircraft_received", "aircraft_received"],
  rate: ["sensor.demo_message_rate", "message_rate"],
  range: ["sensor.demo_max_range", "max_range"],
  snr: ["sensor.demo_signal_to_noise", "signal_to_noise"],
  feed: ["binary_sensor.demo_feed", "feed"],
  passages: ["sensor.demo_passages_today", "passages_today"],
  watch: ["text.demo_watchlist_add", "watch"],
};

const ENTITIES = Object.fromEntries(
  Object.values(KEYS).map(([entity_id, translation_key]) => [
    entity_id,
    { entity_id, platform: "adsb_station", translation_key, device_id: DEVICE },
  ]),
);

function state(value, attributes = {}) {
  return { state: String(value), attributes, last_updated: new Date().toISOString() };
}

function hassFor(sky, { language, dark, units }) {
  const aircraft = sky.aircraft();
  const nearby = aircraft.filter((plane) => plane.distance <= RADIUS_KM);
  const overhead = nearby.find((plane) => plane.distance <= 2.5);
  const passages = PASSAGES.map(({ ago, ...passage }) => ({ ...passage, at: minutesAgo(ago) }));
  const states = {
    [KEYS.overhead[0]]: overhead ? state(overhead.flight, { ...overhead, overhead: true }) : state("unknown"),
    [KEYS.nearby[0]]: state(nearby.length, { aircraft: nearby }),
    [KEYS.received[0]]: state(aircraft.length + 3),
    [KEYS.rate[0]]: state("74.6", { unit_of_measurement: "msg/s" }),
    [KEYS.range[0]]: state("182.4", { unit_of_measurement: "km" }),
    [KEYS.snr[0]]: state("18.7", { unit_of_measurement: "dB" }),
    [KEYS.feed[0]]: state("on"),
    [KEYS.passages[0]]: state(passages.length, { passages }),
    [KEYS.watch[0]]: state(""),
  };
  return {
    entities: ENTITIES,
    states,
    locale: { language },
    themes: { darkMode: dark },
    config: { unit_system: { length: units === "imperial" ? "mi" : "km" } },
    formatEntityState: (s) =>
      s.attributes.unit_of_measurement ? `${s.state} ${s.attributes.unit_of_measurement}` : s.state,
  };
}

// Plays the integration's side of the websocket: the sky on subscribing and
// after every tick; no photos, and a route only for the made-up flights.
export function startDemo(card, options) {
  const sky = new Sky();
  sky.step(0);
  let listener = null;
  let hass = null;

  const connection = {
    subscribeMessage(callback) {
      listener = callback;
      callback(sky.snapshot(options.units, true));
      return Promise.resolve(() => {
        listener = null;
      });
    },
  };
  const callWS = (message) => {
    if (message.type === "adsb_station/look_up_photo") return Promise.resolve({ status: "none" });
    if (message.type === "adsb_station/look_up_route") return Promise.resolve({ status: "unknown" });
    return Promise.reject(new Error("Not in the playground"));
  };
  const callService = () => Promise.resolve();

  const refresh = () => {
    hass = { ...hassFor(sky, options), connection, callWS, callService };
    card.hass = hass;
  };
  refresh();
  setInterval(() => {
    // Ten seconds of flight per tick.
    sky.step(10);
    refresh();
    if (listener) listener(sky.snapshot(options.units, false));
  }, TICK_MS);
}
