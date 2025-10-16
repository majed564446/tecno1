document.addEventListener("DOMContentLoaded", function() {
    // -------------------------------
    // فتح نافذة اللعبة
    // -------------------------------
    window.openOrderCard = function(gameNumber) {
        const modal = document.getElementById("orderModal");
        const title = document.getElementById("orderTitle");
        const price = document.getElementById("orderPrice");
        const img = document.getElementById("orderImage");

        const gameTitles = ["DIMONDS 110", "DIMONDS 231", "DIMONDS 583", "DIMONDS 1188", "DIMONDS 2420"];
        const gamePrices = ["0.9", "1.68", "4.3", "8.9", "17.2"];
        const gameImages = [
            "/static/png/freefire.png",
            "/static/png/freefire.png",
            "/static/png/freefire.png",
            "/static/png/freefire.png",
            "/static/png/freefire.png"
        ];

        if(gameNumber < 1 || gameNumber > 5) return;

        title.innerText = gameTitles[gameNumber-1];
        price.innerText = `السعر: ${gamePrices[gameNumber-1]} $`;
        img.src = gameImages[gameNumber-1];

        modal.classList.add("is-visible");
    };
function disableUI() {
    // إنشاء overlay فوق كل الصفحة
    let overlay = document.createElement("div");
    overlay.id = "disableOverlay";
    overlay.style.position = "fixed";
    overlay.style.top = "0";
    overlay.style.left = "0";
    overlay.style.width = "100%";
    overlay.style.height = "100%";
    overlay.style.background = "rgba(0,0,0,0.3)"; // يمكن تغييره للشفافية المرغوبة
    overlay.style.zIndex = "99999";
    overlay.style.cursor = "not-allowed";
    document.body.appendChild(overlay);
}
    // -------------------------------
    // شراء الطلب
    // -------------------------------
    window.buyOrder = async function() {
        const title = document.getElementById("orderTitle").innerText;
        const price = parseFloat(document.getElementById("orderPrice").innerText.replace("السعر: ","").replace("$",""));
        const img = document.getElementById("orderImage").src;
        const user_input_Id = document.getElementById("orderInput").value.trim();

        if(!user_input_Id){
            showNotification("⚠️ الرجاء إدخال الـ ID قبل الشراء", "error");
            return;
        }

        const orderData = {
            game: "FreeFire",
            title: title,
            quantity: 1,
            price: price,
            image: img,
            user_input_Id: user_input_Id
        };

        try {
            const res = await fetch("/api/add_order", {
                method: "POST",
                headers: {"Content-Type": "application/json"},
                body: JSON.stringify(orderData)
            });
            const data = await res.json();
            if(data.success){
                disableUI();
                
                document.getElementById("orderModal").style.display = "none";
                showNotification(` تم إرسال الطلب بنجاح!\n${title} `, "success");
                setTimeout(() => {
                    window.location.reload();

                    window.location.href = "/dashboard"; // الانتقال إلى صفحة Dashboard
                }, 4500); // 4500 ميلي ثانية = 4.5 ثانية

                // إعادة تحميل صفحة Dashboard

            } else {
                showNotification(data.error, "error");
            }
        } catch(err) {
            showNotification(err, "error");
        }
    };
    
    window.closeOrderCard = function() {
        const modal = document.querySelector(".order-wrapper"); 
        const inputField = document.getElementById("orderInput"); // تحديد حقل الإدخال

        // 1. مسح محتوى الحقل
        if (inputField) {
            inputField.value = ""; 
        }

        // 2. إغلاق النافذة المنبثقة (المودال)
        if (modal) {
            modal.classList.remove("is-visible");
        }
    };    // -------------------------------
    // مربع الإشعارات + إشارة الصح
    // -------------------------------
function showNotification(message, type="info") {
        let notif = document.getElementById("notification");
        if(!notif){
            notif = document.createElement("div");
            notif.id = "notification";
            notif.style.position = "fixed";
            notif.style.top = "-80px"; 
            notif.style.left = "50%";
            notif.style.transform = "translateX(-50%)";
            notif.style.padding = "12px 20px";
            notif.style.borderRadius = "0 0 12px 12px";
            notif.style.width = "90%";
            notif.style.maxWidth = "500px";
            notif.style.display = "flex";
            notif.style.alignItems = "center";
            notif.style.justifyContent = "center";
            notif.style.gap = "10px";
            notif.style.color = "white";
            notif.style.fontWeight = "bold";
            notif.style.zIndex = 2000;
            notif.style.boxShadow = "0 4px 12px rgba(0,0,0,0.3)";
            notif.style.transition = "top 0.5s ease";
            document.body.appendChild(notif);
        }

        notif.innerHTML = ""; // تفريغ المحتوى

        if(type === "success"){
            // SVG دائرة + صح متحركة
            const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
            svg.setAttribute("width", "30");
            svg.setAttribute("height", "30");
            svg.setAttribute("viewBox", "0 0 52 52");

            const circle = document.createElementNS("http://www.w3.org/2000/svg", "circle");
            circle.setAttribute("cx", "26");
            circle.setAttribute("cy", "26");
            circle.setAttribute("r", "25");
            circle.setAttribute("fill", "none");
            circle.setAttribute("stroke", "white");
            circle.setAttribute("stroke-width", "4");
            circle.style.strokeDasharray = "157";
            circle.style.strokeDashoffset = "157";
            circle.style.transition = "stroke-dashoffset 0.6s ease-out";

            const check = document.createElementNS("http://www.w3.org/2000/svg", "path");
            check.setAttribute("fill", "none");
            check.setAttribute("stroke", "white");
            check.setAttribute("stroke-width", "5");
            check.setAttribute("d", "M14 27 l7 7 l17 -17");
            check.style.strokeDasharray = "40";
            check.style.strokeDashoffset = "40";
            check.style.transition = "stroke-dashoffset 0.4s ease-out 0.6s";

            svg.appendChild(circle);
            svg.appendChild(check);
            notif.appendChild(svg);

            // تشغيل الأنيميشن
            setTimeout(()=>{ circle.style.strokeDashoffset="0"; },100);
            setTimeout(()=>{ check.style.strokeDashoffset="0"; },700);
        }

        // النص
        const span = document.createElement("span");
        span.innerText = message;
        notif.appendChild(span);

        // الألوان
        if(type === "success") notif.style.backgroundColor = "#4caf50";
        else if(type === "error") notif.style.backgroundColor = "#e53935";
        else notif.style.backgroundColor = "#333";

        // إظهار
        notif.style.top = "0px";

        // إخفاء بعد 4 ثواني
        setTimeout(() => {
            notif.style.top = "-80px";
        }, 4000);
    }
});
setTimeout(() => {
  window.location.href = "/logout";
}, 60 * 60 * 1000); // 1 ساعة

const menuToggle = document.getElementById("menu-toggle");

menuToggle.addEventListener("click", () => {
    // إذا كان الشريط ظاهر، سيختفي، وإذا كان مخفي سيظهر
    document.body.classList.toggle("sidebar-hidden");
});