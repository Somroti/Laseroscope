// Vive le javascript
let button1 = document.getElementById("access");
button1.addEventListener("mouseover", function() {
	button1.style.textDecorationLine = "underline";
});
button1.addEventListener("mouseout", function() {
	button1.style.textDecorationLine = "none";
});
button1.addEventListener("click", function() {
	document.location.href="main/main.html";
});