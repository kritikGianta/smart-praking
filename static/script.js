// JS can be used for form validation or UI animations
// Live Clock
function updateClock() {
  const now = new Date();
  const clock = document.getElementById("liveClock");
  if (clock) {
    clock.textContent = now.toLocaleTimeString();
  }
}
setInterval(updateClock, 1000);
updateClock();
