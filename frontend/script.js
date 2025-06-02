let map;
let markers = [];
let conversationHistory = [];

// Initialize map
function initMap() {
  map = new google.maps.Map(document.getElementById("map"), {
    center: { lat: -6.2088, lng: 106.8456 }, // Jakarta
    zoom: 12,
    styles: [
      {
        featureType: "poi",
        elementType: "labels",
        stylers: [{ visibility: "off" }],
      },
    ],
  });
}

// Initialize on page load
window.onload = function () {
  initMap();

  // Handle enter key
  document
    .getElementById("user-input")
    .addEventListener("keypress", function (e) {
      if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
      }
    });
};

async function sendMessage() {
  const input = document.getElementById("user-input");
  const message = input.value.trim();

  if (!message) return;

  // Disable input
  input.value = "";
  input.disabled = true;
  document.getElementById("send-btn").disabled = true;

  // Add user message to chat
  addMessage("user", message);

  // Show loading
  const loadingId = addMessage("assistant", '<div class="loading"></div>');

  try {
    const response = await fetch("http://localhost:8000/api/chat", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        message: message,
        conversation_history: conversationHistory,
      }),
    });

    if (!response.ok) {
      throw new Error("Network response was not ok");
    }

    const data = await response.json();

    // Remove loading message
    document.getElementById(loadingId).remove();

    // Add assistant response
    addMessage("assistant", data.message);

    // Update conversation history
    conversationHistory.push(
      { role: "user", content: message },
      { role: "assistant", content: data.message }
    );

    // If there are locations, update map
    if (data.locations && data.locations.length > 0) {
      updateMap(data.locations, data.map_center);
      displayLocations(data.locations);
    }
  } catch (error) {
    document.getElementById(loadingId).remove();
    addMessage("assistant", "Maaf, terjadi kesalahan. Silakan coba lagi.");
    console.error("Error:", error);
  } finally {
    // Re-enable input
    input.disabled = false;
    document.getElementById("send-btn").disabled = false;
    input.focus();
  }
}

function addMessage(sender, content) {
  const messagesContainer = document.getElementById("chat-messages");
  const messageDiv = document.createElement("div");
  const messageId = "msg-" + Date.now();

  messageDiv.id = messageId;
  messageDiv.className = `message ${sender}`;
  messageDiv.innerHTML = `
        <div class="message-content">${content}</div>
    `;

  messagesContainer.appendChild(messageDiv);
  messagesContainer.scrollTop = messagesContainer.scrollHeight;

  return messageId;
}

function updateMap(locations, center) {
  // Clear existing markers
  markers.forEach((marker) => marker.setMap(null));
  markers = [];

  // Create bounds
  const bounds = new google.maps.LatLngBounds();

  // Add markers for each location
  locations.forEach((location, index) => {
    const marker = new google.maps.Marker({
      position: { lat: location.lat, lng: location.lng },
      map: map,
      title: location.name,
      label: String(index + 1),
      animation: google.maps.Animation.DROP,
    });

    // Add info window
    const infoWindow = new google.maps.InfoWindow({
      content: `
                <div style="padding: 10px;">
                    <h3 style="margin: 0 0 5px 0;">${location.name}</h3>
                    <p style="margin: 0 0 10px 0; color: #666;">${
                      location.address
                    }</p>
                    ${
                      location.rating
                        ? `<p style="margin: 0;">Rating: ${location.rating} ⭐</p>`
                        : ""
                    }
                    <a href="#" onclick="getDirections('${
                      location.place_id
                    }')" style="color: #2563eb; text-decoration: none;">
                        Dapatkan Arah →
                    </a>
                </div>
            `,
    });

    marker.addListener("click", () => {
      infoWindow.open(map, marker);
    });

    markers.push(marker);
    bounds.extend(marker.getPosition());
  });

  // Fit map to bounds
  map.fitBounds(bounds);

  // Don't zoom in too much
  const listener = google.maps.event.addListener(map, "idle", function () {
    if (map.getZoom() > 16) map.setZoom(16);
    google.maps.event.removeListener(listener);
  });
}

function displayLocations(locations) {
  const locationList = document.getElementById("location-list");
  locationList.innerHTML = "";

  locations.forEach((location, index) => {
    const locationCard = document.createElement("div");
    locationCard.className = "location-card";
    locationCard.onclick = () => focusLocation(location, index);

    const priceLevel = location.price_level
      ? "💰".repeat(location.price_level)
      : "";

    locationCard.innerHTML = `
            <div class="location-name">${index + 1}. ${location.name}</div>
            <div class="location-address">${location.address}</div>
            <div class="location-meta">
                ${
                  location.rating
                    ? `<span class="rating">⭐ ${location.rating}</span>`
                    : ""
                }
                ${
                  priceLevel
                    ? `<span class="price-level">${priceLevel}</span>`
                    : ""
                }
            </div>
            <a href="#" onclick="event.stopPropagation(); getDirections('${
              location.place_id
            }')" class="directions-btn">
                Lihat Arah
            </a>
        `;

    locationList.appendChild(locationCard);
  });
}

function focusLocation(location, index) {
  map.setCenter({ lat: location.lat, lng: location.lng });
  map.setZoom(16);

  // Trigger click on marker to show info window
  google.maps.event.trigger(markers[index], "click");
}

async function getDirections(placeId) {
  try {
    const response = await fetch(
      `http://localhost:8000/api/directions/${placeId}`
    );
    const data = await response.json();

    // Open Google Maps in new tab
    window.open(data.url, "_blank");
  } catch (error) {
    console.error("Error getting directions:", error);
    alert("Maaf, tidak dapat membuka arah. Silakan coba lagi.");
  }
}
