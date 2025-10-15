async function loadHostels() {
  const res = await fetch("https://ucc-campus-hostel.onrender.com/api/hostels");
  const hostels = await res.json();

  const list = document.getElementById("hostel-list");
  list.innerHTML = "";

  hostels.forEach((h) => {
    const div = document.createElement("div");
    div.className = "hostel-item";
    div.innerHTML = `
      <h3>${h.name}</h3>
      <p><b>Location:</b> ${h.location}</p>
      <img src="https://ucc-campus-hostel.onrender.com/${h.image1}" alt="Hostel image 1">
      <img src="https://ucc-campus-hostel.onrender.com/${h.image2}" alt="Hostel image 2">
      <p><b>Contact:</b> ${h.contact}</p>
    `;
    list.appendChild(div);
  });
}
