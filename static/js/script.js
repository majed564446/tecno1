
const menuToggle = document.getElementById("menu-toggle");

menuToggle.addEventListener("click", () => {
    // إذا كان الشريط ظاهر، سيختفي، وإذا كان مخفي سيظهر
    document.body.classList.toggle("sidebar-hidden");
});
setTimeout(() => {
  window.location.href = "/logout";
}, 60 * 60 * 1000); // 1 ساعة

// Sidebar & Buttons
function menuClick(section) {
    document.getElementById('menu-result').innerText = "لقد ضغطت على: " + section;
}

function buttonClicked(num) {
    document.getElementById('button-result').innerText = "لقد ضغطت على اللعبة رقم: " + num;
}

function logout() {
    window.location.href = '/logout';
}

function mycoin() {
    alert("رصيدك الحالي: 5000 عملة");
}
    

document.addEventListener("DOMContentLoaded", function() {
    const sidebar = document.querySelector('.sidebar');
    const menuToggle = document.getElementById('menu-toggle');
    const notifications = document.getElementById('notifications');

    // زر القائمة الجانبية
    menuToggle.addEventListener('click', () => {
        if (sidebar.style.display === 'none' || sidebar.style.display === '') {
            sidebar.style.display = 'block';
        } else {
            sidebar.style.display = 'none';
        }
    });

    // زر الإشعارات
    notifications.addEventListener('click', () => {
        alert("هنا تظهر الإشعارات");
    });
});
function goToGame(gameNumber) {
    if (gameNumber === 1) window.location.href = "game1.html";
    else if (gameNumber === 2) window.location.href = "socal.html";
    else if (gameNumber === 3) window.location.href = "game3.html";
}








document.getElementById("searchInput").addEventListener("keypress", function(e) {
  if (e.key === "Enter") {
    const input = e.target.value.toLowerCase();
    const result = document.getElementById("searchResult");

    if (input.includes("لعبة 1")) {
      result.innerHTML = "🔎 تم العثور على لعبة 1 <a href='game1.html'>انتقل</a>";
    } else if (input.includes("لعبة 2")) {
      result.innerHTML = "🔎 تم العثور على لعبة 2 <a href='socal.html'>انتقل</a>";
    } else {
      result.innerHTML = "❌ لم يتم العثور على نتائج.";
    }
  }
});


function showBalance(userId) {
  alert("رصيدك الحالي: " + getBalance(userId) + "$");
}
function updateBalance(userId) {
  document.getElementById("userBalance").innerText = getBalance(userId);
}

function goToPage(url) {
    window.location.href = url;
}
