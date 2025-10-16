document.addEventListener("DOMContentLoaded", function() {
    const track = document.querySelector('.carousel-track');
    const items = document.querySelectorAll('.carousel-item');
    const total = items.length;
    let index = 0;

    setInterval(() => {
        index = (index + 1) % total;
        track.style.transform = `translateX(-${index * 100}%)`;
    }, 4000); // كل 4 ثواني
});

const menuToggle = document.getElementById("menu-toggle");

menuToggle.addEventListener("click", () => {
    // إذا كان الشريط ظاهر، سيختفي، وإذا كان مخفي سيظهر
    document.body.classList.toggle("sidebar-hidden");
});

// Sidebar & Buttons
function menuClick(section) {
    document.getElementById('menu-result').innerText = "لقد ضغطت على: " + section;
}

function buttonClicked(num) {
    document.getElementById('button-result').innerText = "لقد ضغطت على اللعبة رقم: " + num;
}

function logout() {
    alert("تم تسجيل الخروج");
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
    if (gameNumber === 1) window.location.href = "/facebook";
    else if (gameNumber === 2) window.location.href = "/instagram";
    else if (gameNumber === 3) window.location.href = "/youtube";
}


setTimeout(() => {
  window.location.href = "/logout";
}, 60 * 60 * 1000); // 1 ساعة
document.getElementById("searchInput").addEventListener("keypress", function(e) {
  if (e.key === "Enter") {
    const input = e.target.value.toLowerCase();
    const result = document.getElementById("searchResult");

    if (input.includes("لعبة 1")) {
      result.innerHTML = "🔎 تم العثور على لعبة 1 <a href='game1.html'>انتقل</a>";
    } else if (input.includes("لعبة 2")) {
      result.innerHTML = "🔎 تم العثور على لعبة 2 <a href='game2.html'>انتقل</a>";
    } else {
      result.innerHTML = "❌ لم يتم العثور على نتائج.";
    }
  }
});
function goToPage(url) {
    window.location.href = url;
}

