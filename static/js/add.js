document.addEventListener("DOMContentLoaded", function() {

    // ==== فتح بطاقة الطلب ====
    window.openOrderCard = function(gameNumber) {
        const modal = document.getElementById("orderModal");
        const title = document.getElementById("orderTitle");
        const wallet = document.getElementById("orderPrice");
        const img = document.getElementById("orderImage");

        if (!modal || !title || !wallet || !img) return;

        const gameTitles = ["سيرياتيل كاش", "ام تي ان كاش", "شام كاش سوري","شام كاش دولار","بايير"];
        const gameWallets = ["0912345678", "0912345678", "0912345678", "0912345678","P12345678"];
        const gameImages = [
            "/static/png/syrcash.png",
            "/static/png/mtncash.png",
            "/static/png/shamcash_sy.png",
            "/static/png/shamcash_$.png",
            "/static/png/payeer.png",
        ];

        if(gameNumber < 1 || gameNumber > 5) return;

        title.innerText = gameTitles[gameNumber-1];
        wallet.innerText = `يرجى التحويل على المحفظة التالية: ${gameWallets[gameNumber-1]}`;
        img.src = gameImages[gameNumber-1];

        // عرض البطاقة
        modal.style.display = "flex";
        modal.style.flexDirection = "column"; // لتنسيق المحتوى عمودياً
    };

    // ==== إغلاق البطاقة عند الضغط خارجها ====
    window.onclick = function(event) {
        const modal = document.getElementById("orderModal");
        if(event.target === modal) {
            modal.style.display = "none";
        }
    };

    // ==== إلغاء الطلب ====
    window.cancelOrder = function() {
        const modal = document.getElementById("orderModal");
        if(modal) modal.style.display = "none";
    };

    // ==== إرسال الطلب ====
    window.buyOrder = function() {
        const title = document.getElementById("orderTitle")?.innerText;
        const wallet = document.getElementById("orderPrice")?.innerText;
        const amount = document.getElementById("orderAmount")?.value.trim();
        const txid = document.getElementById("orderTxid")?.value.trim();

        if(!amount || !txid){
            showNotification("⚠️ الرجاء إدخال كل الحقول المطلوبة: المبلغ ورقم العملية", "error");
            return;
        }

        fetch('/topup', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                username: "{{ username }}",     
                amount: parseInt(amount),       
                txid: txid,                     
                payment_type: title             
            })
        })
        .then(res => res.json())
        .then(data => {
            if(data.message){
                showNotification(`تم إرسال الطلب بنجاح!\n${title}`, "success");
                document.getElementById("orderModal").style.display = "none";
            } else if(data.error){
                showNotification(` ${data.error}`, "error");
            }
        })
        .catch(err => {
            console.error(err);
            showNotification("⚠️ حدث خطأ أثناء إرسال الطلب", "error");
        });
    };

    // ==== الإشعارات ====
    function showNotification(message, type="info") {
        let notif = document.getElementById("notification");
        if(!notif){
            notif = document.createElement("div");
            notif.id = "notification";
            notif.style.position = "fixed";
            notif.style.top = "-100px"; 
            notif.style.left = "50%";
            notif.style.transform = "translateX(-50%)";
            notif.style.padding = "15px 20px";
            notif.style.borderRadius = "12px";
            notif.style.minWidth = "280px";
            notif.style.fontWeight = "bold";
            notif.style.textAlign = "center";
            notif.style.color = "white";
            notif.style.zIndex = 3000;
            notif.style.display = "flex";
            notif.style.alignItems = "center";
            notif.style.justifyContent = "center";
            notif.style.gap = "10px";
            notif.style.boxShadow = "0 4px 12px rgba(0,0,0,0.3)";
            notif.style.transition = "top 0.6s ease";
            document.body.appendChild(notif);
        }

        notif.innerText = message;

        if(type === "success") notif.style.backgroundColor = "#4caf50";
        else if(type === "error") notif.style.backgroundColor = "#e53935";
        else notif.style.backgroundColor = "#333";

        notif.style.top = "30px";
        setTimeout(() => { notif.style.top = "-100px"; }, 4000);
    }

    // ==== Toggle sidebar ====
    const menuToggle = document.getElementById("menu-toggle");
    if(menuToggle){
        menuToggle.addEventListener("click", () => {
            document.body.classList.toggle("sidebar-hidden");
        });
    }

});
