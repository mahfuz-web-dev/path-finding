let map;
let nodes = [];
let edges = [];
let markers = {};
let routeLine = null;
let edgeLines = [];
let showGraphEdges = false;
let toastTimer;

const $ = (id) => document.getElementById(id);
const colors = { route: "#3768e8", source: "#16a477", destination: "#e45e65" };

function showToast(message) {
  const toast = $("toast");
  toast.textContent = message;
  toast.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toast.classList.remove("show"), 3000);
}

function getCookie(name) {
  const match = document.cookie.match(new RegExp("(^| )" + name + "=([^;]+)"));
  return match ? decodeURIComponent(match[2]) : "";
}

async function apiRequest(path, payload = null) {
  const options = { method: payload ? "POST" : "GET", headers: {} };
  if (payload) {
    options.headers["Content-Type"] = "application/json";
    options.headers["X-CSRFToken"] = getCookie("csrftoken");
    options.body = JSON.stringify(payload);
  }
  const response = await fetch(`/api/${path}`, options);
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "Request failed.");
  return data;
}

async function loadGraph() {
  try {
    const data = await apiRequest("nodes/");
    nodes = data.nodes;
    edges = data.edges;
    populateSelects();
    if (map) renderMarkers();
  } catch (error) {
    showToast(`Could not load graph: ${error.message}`);
  }
}

function populateSelects() {
  ["source", "destination"].forEach((id) => {
    const select = $(id);
    const previous = select.value;
    select.innerHTML = "";
    nodes.forEach((node) => {
      const option = document.createElement("option");
      option.value = node.id;
      option.textContent = `${node.id} · ${node.name}`;
      select.appendChild(option);
    });
    if (previous && nodes.some((node) => node.id === previous)) select.value = previous;
  });
  $("source").value = "A";
  $("destination").value = "P";
}

function markerIcon(color, scale = 8) {
  return {
    path: google.maps.SymbolPath.CIRCLE,
    fillColor: color,
    fillOpacity: 1,
    strokeColor: "#ffffff",
    strokeWeight: 2,
    scale,
  };
}

function renderMarkers() {
  if (!map) return;
  Object.values(markers).forEach((marker) => marker.setMap(null));
  markers = {};
  nodes.forEach((node) => {
    const marker = new google.maps.Marker({
      map,
      position: { lat: node.lat, lng: node.lng },
      title: `${node.id} · ${node.name}`,
      label: { text: node.id, color: "#fff", fontSize: "9px", fontWeight: "700" },
      icon: markerIcon("#8997ad", 8),
    });
    marker.addListener("click", () => {
      const source = $("source").value;
      const destination = $("destination").value;
      if (node.id === source || node.id === destination) {
        showToast(`${node.name} is already selected.`);
      } else {
        // Clicking a map node fills the destination; users can still change either dropdown.
        $("destination").value = node.id;
        updateMarkerStyles();
        showToast(`Destination selected: ${node.name}`);
      }
    });
    markers[node.id] = marker;
  });
  updateMarkerStyles();
  if (showGraphEdges) drawGraphEdges();
}

function updateMarkerStyles() {
  if (!map) return;
  const source = $("source").value;
  const destination = $("destination").value;
  nodes.forEach((node) => {
    const marker = markers[node.id];
    if (!marker) return;
    const isSource = node.id === source;
    const isDestination = node.id === destination;
    marker.setIcon(markerIcon(isSource ? colors.source : isDestination ? colors.destination : "#8997ad", isSource || isDestination ? 10 : 7));
    marker.setZIndex(isSource || isDestination ? 100 : 1);
  });
}

function clearRoute() {
  if (routeLine) {
    routeLine.setMap(null);
    routeLine = null;
  }
}

function drawRoute(path) {
  clearRoute();
  if (!path || path.length === 0) return;
  const coordinates = path.map((id) => {
    const node = nodes.find((item) => item.id === id);
    return { lat: node.lat, lng: node.lng };
  });
  routeLine = new google.maps.Polyline({
    path: coordinates,
    geodesic: true,
    strokeColor: colors.route,
    strokeOpacity: 0.95,
    strokeWeight: 5,
    map,
  });
  const bounds = new google.maps.LatLngBounds();
  coordinates.forEach((point) => bounds.extend(point));
  if (coordinates.length === 1) map.setCenter(coordinates[0]);
  else map.fitBounds(bounds, 65);
}

function drawGraphEdges() {
  clearGraphEdges();
  edges.forEach((edge) => {
    const a = nodes.find((node) => node.id === edge.from);
    const b = nodes.find((node) => node.id === edge.to);
    const line = new google.maps.Polyline({
      path: [{ lat: a.lat, lng: a.lng }, { lat: b.lat, lng: b.lng }],
      strokeColor: "#9eabc0",
      strokeOpacity: 0.65,
      strokeWeight: 2,
      map,
      clickable: false,
    });
    edgeLines.push(line);
  });
}

function clearGraphEdges() {
  edgeLines.forEach((line) => line.setMap(null));
  edgeLines = [];
}

function renderResult(result) {
  $("result-section").hidden = false;
  $("metric-distance").textContent = result.distance_km === null ? "No route" : `${result.distance_km.toFixed(3)} km`;
  $("metric-time").textContent = `${result.execution_time_ms.toFixed(4)} ms`;
  $("metric-visited").textContent = result.visited_count;
  $("metric-path-count").textContent = result.path_node_count;
  $("path-title").textContent = `${result.algorithm.toUpperCase()} route`;
  const sequence = $("path-sequence");
  sequence.innerHTML = "";
  result.path.forEach((nodeId, index) => {
    const node = nodes.find((item) => item.id === nodeId);
    const chip = document.createElement("span");
    chip.className = "path-node";
    chip.textContent = `${nodeId} · ${node.name}`;
    sequence.appendChild(chip);
    if (index < result.path.length - 1) {
      const arrow = document.createElement("span");
      arrow.className = "path-arrow";
      arrow.textContent = "→";
      sequence.appendChild(arrow);
    }
  });
  $("visited-list").textContent = `Exploration order: ${result.visited_nodes.join(" → ")}`;
  drawRoute(result.path);
}

function setBusy(button, busy, label) {
  button.disabled = busy;
  if (busy) {
    button.dataset.originalText = button.textContent;
    button.textContent = label;
  } else {
    button.textContent = button.dataset.originalText || label;
  }
}

async function findRoute() {
  const button = $("find-button");
  setBusy(button, true, "Calculating…");
  try {
    const data = await apiRequest("find-path/", {
      source: $("source").value,
      destination: $("destination").value,
      algorithm: $("algorithm").value,
    });
    renderResult(data.result);
    $("comparison-section").hidden = true;
    showToast("Path calculated successfully.");
  } catch (error) {
    showToast(error.message);
  } finally {
    setBusy(button, false);
    updateMarkerStyles();
  }
}

async function compareRoutes() {
  const button = $("compare-button");
  setBusy(button, true, "Comparing…");
  try {
    const data = await apiRequest("compare/", {
      source: $("source").value,
      destination: $("destination").value,
    });
    const tbody = $("comparison-body");
    tbody.innerHTML = "";
    const labels = { bfs: "BFS", dfs: "DFS", dijkstra: "Dijkstra", astar: "A*" };
    Object.entries(data.results).forEach(([key, result]) => {
      const row = document.createElement("tr");
      const values = [
        labels[key],
        result.distance_km === null ? "No route" : `${result.distance_km.toFixed(3)} km`,
        result.visited_count,
        `${result.execution_time_ms.toFixed(4)} ms`,
        result.path_node_count,
      ];
      values.forEach((value) => {
        const cell = document.createElement("td");
        cell.textContent = value;
        row.appendChild(cell);
      });
      tbody.appendChild(row);
    });
    $("comparison-section").hidden = false;
    $("result-section").hidden = true;
    // Display Dijkstra's optimal route after the comparison.
    renderResult(data.results.dijkstra);
    showToast("All four algorithms compared.");
    $("comparison-section").scrollIntoView({ behavior: "smooth", block: "start" });
  } catch (error) {
    showToast(error.message);
  } finally {
    setBusy(button, false);
  }
}

function initMap() {
  const center = { lat: 23.742, lng: 90.398 };
  map = new google.maps.Map($("map"), {
    center,
    zoom: 13,
    mapTypeControl: false,
    streetViewControl: false,
    fullscreenControl: true,
    clickableIcons: false,
    styles: [
      { featureType: "poi", elementType: "labels", stylers: [{ visibility: "off" }] },
      { featureType: "transit", elementType: "labels.icon", stylers: [{ visibility: "simplified" }] },
    ],
  });
  loadGraph();
}
window.initMap = initMap;

document.addEventListener("DOMContentLoaded", () => {
  if (window.MAPS_KEY_MISSING) {
    $("map").innerHTML = '<div class="map-placeholder"><strong>Google Maps API key required</strong><span>Add GOOGLE_MAPS_API_KEY to your .env file, then restart Django.</span></div>';
    loadGraph();
  }
  $("find-button").addEventListener("click", findRoute);
  $("compare-button").addEventListener("click", compareRoutes);
  $("source").addEventListener("change", updateMarkerStyles);
  $("destination").addEventListener("change", updateMarkerStyles);
  $("algorithm").addEventListener("change", () => {
    const notes = {
      bfs: "Explores level by level. Finds the fewest edges, not necessarily the shortest weighted distance.",
      dfs: "Explores deeply before backtracking. Does not guarantee a shortest path.",
      dijkstra: "Guarantees a minimum weighted path when all edge weights are non-negative.",
      astar: "Uses travelled distance plus straight-line distance-to-go as its heuristic.",
    };
    $("algorithm-note").textContent = notes[$("algorithm").value];
  });
  $("swap-button").addEventListener("click", () => {
    const oldSource = $("source").value;
    $("source").value = $("destination").value;
    $("destination").value = oldSource;
    updateMarkerStyles();
  });
  $("show-edges").addEventListener("click", () => {
    showGraphEdges = !showGraphEdges;
    $("show-edges").setAttribute("aria-pressed", String(showGraphEdges));
    $("show-edges").textContent = showGraphEdges ? "Hide connections" : "Show connections";
    if (showGraphEdges) drawGraphEdges();
    else clearGraphEdges();
  });
  $("reset-button").addEventListener("click", () => {
    $("source").value = "A";
    $("destination").value = "P";
    $("algorithm").value = "dijkstra";
    $("algorithm").dispatchEvent(new Event("change"));
    $("result-section").hidden = true;
    $("comparison-section").hidden = true;
    clearRoute();
    updateMarkerStyles();
    if (map) { map.setCenter({ lat: 23.742, lng: 90.398 }); map.setZoom(13); }
    showToast("Map and results reset.");
  });
});
