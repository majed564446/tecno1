document.addEventListener("DOMContentLoaded", function() {
    const fromDateInput = document.getElementById("fromDate");
    const toDateInput = document.getElementById("toDate");
    const searchBtn = document.getElementById("searchBtn");

    // === تعيين التاريخ اليوم تلقائيًا ===


    async function fetchOrders() {
        try {
            const res = await fetch("/api/my_orders");
            if(!res.ok) throw new Error("فشل تحميل الطلبات");
            const data = await res.json();
            return data;
        } catch(err) {
            console.error(err);
            return [];
        }
    }

    function renderOrdersList(orders) {
        const sections = {
            pending: document.getElementById("pendingOrders"),
            accepted: document.getElementById("acceptedOrders"),
            rejected: document.getElementById("rejectedOrders"),
            all: document.getElementById("allOrders")
        };

        // تفريغ الأقسام
        Object.values(sections).forEach(sec => sec.innerHTML = "");

        if(orders.length === 0){
            Object.values(sections).forEach(sec => sec.innerHTML = "<p>🚫 لا يوجد طلبات بعد</p>");
            return;
        }

        orders.forEach(order => {
            const card = document.createElement("div");
            card.classList.add("order-card");

            if(order.status === "قيد الانتظار") card.classList.add("pending");
            else if(order.status === "مقبول") card.classList.add("accepted");
            else if(order.status === "مرفوض") card.classList.add("rejected");
            
            card.innerHTML = `
                <div class="order-details">
                    <h3>المنتج : ${order.title}</h3>
                    <img src="${order.image}" alt="${order.title}">
                    <p>الكمية: ${order.quantity}</p>
                    <p>السعر: ${order.price} $</p>
                    <div>
                        <p>تاريخ الطلب: ${new Date(order.created_at).toLocaleString()}</p>
                        <p class="status">${order.status}</p>
                    </div>
                </div>
            `;

            if(order.status === "قيد الانتظار") sections.pending.appendChild(card);
            else if(order.status === "مقبول") sections.accepted.appendChild(card);
            else if(order.status === "مرفوض") sections.rejected.appendChild(card);

            sections.all.appendChild(card.cloneNode(true));
        });
    }

    async function renderOrders() {
        let orders = await fetchOrders();

        // فلتر حسب التاريخ
        const fromDate = fromDateInput?.value;
        const toDate = toDateInput?.value;
        if(fromDate && toDate){
            const from = new Date(fromDate);
            const to = new Date(toDate);
            orders = orders.filter(o => {
                const d = new Date(o.created_at);
                return d >= from && d <= to;
            });
        }

        // ترتيب من الأحدث
        orders.sort((a,b) => new Date(b.created_at) - new Date(a.created_at));

        renderOrdersList(orders);
    }

    window.showSection = function(section) {
        ["pendingSection","acceptedSection","rejectedSection","allSection"].forEach(id => {
            document.getElementById(id).style.display = "none";
        });
        const sectionMap = {
            pending: "pendingSection",
            accepted: "acceptedSection",
            rejected: "rejectedSection",
            all: "allSection"
        };
        document.getElementById(sectionMap[section]).style.display = "block";
    };

    searchBtn?.addEventListener("click", renderOrders);

    // تحميل الطلبات أول مرة
    renderOrders();

    // تحديث الطلبات بعد إضافة طلب جديد
    window.refreshOrders = renderOrders;
});

// تسجيل خروج تلقائي بعد ساعة
setTimeout(() => {
  window.location.href = "/logout";
}, 60 * 60 * 1000);
