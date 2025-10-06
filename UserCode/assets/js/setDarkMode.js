function SetModeToDarkMode() {
  const DarkMode = "darkMode";
  document.getElementById("canvas").classList.add(DarkMode);
  document.getElementById("controls").classList.add(DarkMode);
  document.getElementById("jsonPreview").classList.add(DarkMode);
}

SetModeToDarkMode();
