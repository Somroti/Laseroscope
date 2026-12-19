// Vive le javascript 2
let discord_button = document.getElementById("discord");
discord_button.addEventListener("mouseover", function() {
	discord_button.style.height = "32px";
});
discord_button.addEventListener("mouseout", function() {
	discord_button.style.height = "30px";
});

let github_button = document.getElementById("github");
github_button.addEventListener("mouseover", function() {
	github_button.style.height = "32px";
});
github_button.addEventListener("mouseout", function() {
	github_button.style.height = "30px";
});

let titre = document.getElementById("title");
titre.addEventListener("mouseover", function() {
	titre.innerHTML = '<img src="../src/logo.png" class="logo"> Laseroscope <img src="../src/logo.png" class="logo">';
});
titre.addEventListener("mouseout", function() {
	titre.innerHTML = "Laseroscope";
});
