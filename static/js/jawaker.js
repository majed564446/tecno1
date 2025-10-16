document.addEventListener("DOMContentLoaded", function () {
    // ----------------------------------------------------
    // التحديدات الرئيسية للعناصر
    // ----------------------------------------------------
    const orderWrapper = document.querySelector(".order-wrapper"); 
    
    const orderTitle = document.getElementById("orderTitle");
    const orderImage = document.getElementById("orderImage");
    const orderPriceDisplay = document.getElementById("orderPrice"); // لعرض السعر (الفقاعة)
    const orderInput = document.getElementById("orderInput");       // حقل ID اللاعب (تمت إضافته في HTML)
    const quantityInput = document.getElementById("quantityInput"); // حقل الكمية (تمت إضافته في HTML)
    
    // ----------------------------------------------------
    // 1. حساب السعر (تلقائي عند تغيير الكمية)
    // ----------------------------------------------------
    window.calculatePrice = function () {
        // التحقق من وجود الحقل أولاً
        if (!quantityInput) return;
        
        // قراءة الكمية مباشرة من الحقل
        const qty = parseInt(quantityInput.value) || 0; 
        
        // ثابت سعر الوحدة (0.0001124)
        const pricePerUnit = 0.0001124;
        
        // حساب السعر الإجمالي وتنسيقه لـ 3 خانات عشرية (لإظهار دقة أعلى)
        const totalPrice = (qty * pricePerUnit).toFixed(3);
        
        // تحديث النص داخل عنصر السعر (الفقاعة)
        if (orderPriceDisplay) {
            orderPriceDisplay.innerText = `$ ${totalPrice}`; 
        }
    };
    
    // 🆕 ربط حقل الكمية بوظيفة حساب السعر ليتم التحديث تلقائياً
    if (quantityInput) {
        quantityInput.addEventListener("input", window.calculatePrice);
        
        // حساب السعر الأولي عند تحميل الصفحة
        window.calculatePrice();
    }
    
    // ----------------------------------------------------
    // 2. فتح بطاقة الطلب (يستخدم فئة CSS للحركة السلسة)
    // ----------------------------------------------------
    window.openOrderCard = function (gameNumber) {
        
        // *تحديث بيانات المنتج (مثال)*
        if (gameNumber === 1) {
            orderTitle.innerText = "توكنز جواكر";
            orderImage.src = "/static/png/jawaker.png";
            
            // تهيئة حقل الكمية وإعادة حساب السعر
            if (quantityInput) {
                quantityInput.value = 10000;
                // التأكد من إعادة حساب السعر بعد تحديث الكمية
                calculatePrice(); 
            }
        }

        // تطبيق الفئة لفتح النافذة بالحركة السلسة
        if (orderWrapper) {
            orderWrapper.classList.add("is-visible");
        }
    };

    // ----------------------------------------------------
    // 3. إغلاق بطاقة الطلب (مسح الحقول واستخدام فئة CSS)
    // ----------------------------------------------------
    window.closeOrderCard = function () {
        // 1. مسح محتوى حقل ID اللاعب (ID اللاعب ليس موجود حاليًا، لكن للحماية)
        if (orderInput) {
            orderInput.value = ""; 
        }
        
        // 2. إعادة تعيين حقل الكمية للقيمة الافتراضية
        if (quantityInput) {
            quantityInput.value = 10000; 
            // إعادة حساب السعر للعرض الافتراضي
            calculatePrice(); 
        }
        
        // 3. إزالة الفئة 'is-visible' لبدء حركة الإغلاق السلسة
        if (orderWrapper) {
            orderWrapper.classList.remove("is-visible");
        }
    };

    // ----------------------------------------------------
    // 4. دالة الشراء
    // ----------------------------------------------------
    window.buyOrder = async function () {
        // قراءة القيم مباشرة من الحقول
        const playerID = orderInput ? orderInput.value.trim() : ''; 
        const qty = quantityInput ? parseInt(quantityInput.value) || 0 : 0; 
        
        const title = orderTitle.innerText;
        const priceText = orderPriceDisplay.innerText;
        const imgSrc = orderImage.src;

        // التحقق من ID اللاعب (الذي تم إزالته بالخطأ من HTML، لكن سنفترض وجوده)
        if (playerID.length === 0) {
             showNotification(`⚠️ الرجاء إدخال ايدي اللعب.`, "error");
             return;
        }

        // التحقق من الحد الأدنى للكمية
        if (qty < 10000) {
            showNotification(`⚠️ لا يمكنك الطلب بأقل من 10000`, "error");
            return;
        }

        const totalPrice = parseFloat(priceText.replace(/[^\d.]/g, ""));

        const orderData = { 
            game: "Jawaker", 
            title, 
            quantity: qty, 
            price: totalPrice, 
            image: imgSrc, 
            player_id: playerID 
        };

        try {
            // ... (تنفيذ طلب الإرسال إلى السيرفر) ...
            const res = await fetch("/api/add_order", {
                 method: "POST",
                 headers: { "Content-Type": "application/json" },
                 body: JSON.stringify(orderData),
            });
            const data = await res.json();

            if (data.success) {
                disableUI();
                window.closeOrderCard(); // استخدام دالة الإغلاق الجديدة والسلسة
                showNotification(`✅ تم إرسال الطلب بنجاح!\n${title}`, "success");
                setTimeout(() => window.location.href = "/dashboard", 2000);
            } else {
                showNotification(data.error || "حدث خطأ", "error");
            }
        } catch (err) {
            showNotification(err.message || err, "error");
        }
    };
    
    // 5. إغلاق عند الضغط على الخلفية
     window.addEventListener("click", function (event) {
        if (event.target === orderWrapper) {
            window.closeOrderCard();
        }
    });

    // 6. Toggle Sidebar
    const menuToggle = document.getElementById("menu-toggle");
    if (menuToggle) {
        menuToggle.addEventListener("click", () => {
            document.body.classList.toggle("sidebar-hidden");
        });
    }
    
    // 7. دالة تعطيل الواجهة (تبقى كما هي)
    function disableUI() {
        let overlay = document.createElement("div");
        overlay.id = "disableOverlay";
        overlay.style.position = "fixed";
        overlay.style.top = "0";
        overlay.style.left = "0";
        overlay.style.width = "100%";
        overlay.style.height = "100%";
        overlay.style.background = "rgba(0,0,0,0.3)"; 
        overlay.style.zIndex = "99999";
        overlay.style.cursor = "not-allowed";
        document.body.appendChild(overlay);
    }
    
});

// إشعارات منبثقة (تبقى كما هي)
function showNotification(message, type = "info") {
    let notif = document.getElementById("notification");
    if (!notif) {
        notif = document.createElement("div");
        notif.id = "notification";
        // ... (بقية كود التنسيق للإشعار) ...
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

    notif.innerHTML = "";
    
    // ... (كود SVG و الأيقونات) ...
    if (type === "success") {
        const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
        svg.setAttribute("width", "28");
        svg.setAttribute("height", "28");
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

        setTimeout(() => circle.style.strokeDashoffset = "0", 100);
        setTimeout(() => check.style.strokeDashoffset = "0", 700);
    }
    
    const span = document.createElement("span");
    span.innerText = message;
    notif.appendChild(span);

    if (type === "success") notif.style.backgroundColor = "#4caf50";
    else if (type === "error") notif.style.backgroundColor = "#e53935";
    else notif.style.backgroundColor = "#333";

    notif.style.top = "30px";
    notif.onclick = () => notif.style.top = "-100px"; 
    setTimeout(() => notif.style.top = "-100px", 4000);
}

// تسجيل خروج تلقائي (يبقى كما هو)
setTimeout(() => {
    window.location.href = "/logout";
}, 60 * 60 * 1000);