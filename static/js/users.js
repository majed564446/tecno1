document.addEventListener("DOMContentLoaded", () => {
    fetchUsers();

    // ربط البحث
    const searchInput = document.getElementById("searchInput");
    searchInput.addEventListener("input", () => {
        const query = searchInput.value.trim().toLowerCase();
        filterUsers(query);
    });
});

let allUsers = []; // لتخزين كل المستخدمين من API

function fetchUsers() {
    fetch("/api/users")
        .then(res => res.json())
        .then(data => {
            allUsers = data.users || [];
            renderUsers(allUsers);
        })
        .catch(err => {
            console.error("حدث خطأ عند جلب المستخدمين:", err);
        });
}

function renderUsers(users) {
    const container = document.getElementById("usersContainer");
    container.innerHTML = "";

    if (users.length === 0) {
        container.innerHTML = "<p>لا يوجد مستخدمين.</p>";
        return;
    }

    users.forEach(u => {
        // تحويل الرصيد إلى int دائمًا
        
        const balance = parseInt(u.balance , 10);

        const card = document.createElement("div");
        card.classList.add("user-card");

        card.innerHTML = `
            <p><strong>اسم المستخدم:</strong> ${u.name}</p>
            <p><strong>ID:</strong> ${u.id}</p>
            <p><strong>البريد الإلكتروني:</strong> ${u.email}</p>
            <p><strong>الرصيد:</strong> <span class="user-balance">${balance}</span> $</p>
            <button class="details-btn">تفاصيل</button>
            <div class="user-details">
                <p><strong>تفاصيل إضافية:</strong></p>
                <p>اسم المستخدم: ${u.name}</p>
                <p>ID: ${u.id}</p>
                <p>البريد الإلكتروني: ${u.email}</p>
                <p>الرصيد الحالي: <span class="detail-balance">${balance}</span> $</p>
                <button class="add-balance">إضافة رصيد</button>
                <button class="withdraw">سحب رصيد</button>
            </div>
        `;

        container.appendChild(card);

        // إظهار/إخفاء التفاصيل
        const detailsBtn = card.querySelector(".details-btn");
        const detailsDiv = card.querySelector(".user-details");
        detailsBtn.addEventListener("click", () => {
            detailsDiv.style.display = detailsDiv.style.display === "flex" ? "none" : "flex";
        });

        // زر إضافة الرصيد
        const addBtn = card.querySelector(".add-balance");
        addBtn.addEventListener("click", async () => {
            const amount = parseFloat(prompt("كم المبلغ المراد إضافته؟"));
            if (isNaN(amount) || amount <= 0) return alert("الرجاء إدخال مبلغ صالح");

            const newBalance = balance + amount;

            try {
                const res = await fetch("/api/update_balance", {
                    method: "PUT",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ user_id: u.id, new_balance: newBalance })
                });
                const data = await res.json();
                if (data.error) return alert(`⚠️ ${data.error}`);

                u.balance = newBalance;
                card.querySelector(".user-balance").textContent = newBalance;
                card.querySelector(".detail-balance").textContent = newBalance;
                alert(`✅ تم إضافة ${amount} $ للمستخدم ${u.name}`);
            } catch (err) {
                console.error(err);
                alert("⚠️ حدث خطأ أثناء تحديث الرصيد");
            }
        });

        // زر سحب الرصيد
        const withdrawBtn = card.querySelector(".withdraw");
        withdrawBtn.addEventListener("click", async () => {
            const amount = parseFloat(prompt("كم المبلغ المراد سحبه؟"));
            if (isNaN(amount) || amount <= 0) return alert("الرجاء إدخال مبلغ صالح");
            if (amount > u.balance) return alert("⚠️ لا يمكن سحب أكثر من الرصيد الحالي");

            const newBalance = u.balance - amount;

            try {
                const res = await fetch("/api/update_balance", {
                    method: "PUT",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ user_id: u.id, new_balance: newBalance })
                });
                const data = await res.json();
                if (data.error) return alert(`⚠️ ${data.error}`);

                u.balance = newBalance;
                card.querySelector(".user-balance").textContent = newBalance;
                card.querySelector(".detail-balance").textContent = newBalance;
                alert(`✅ تم سحب ${amount} $ من المستخدم ${u.name}`);
            } catch (err) {
                console.error(err);
                alert("⚠️ حدث خطأ أثناء تحديث الرصيد");
            }
        });
    });
}

// دالة للفلترة حسب البحث
function filterUsers(query) {
    if (!query) {
        renderUsers(allUsers);
        return;
    }

    const filtered = allUsers.filter(u =>
        u.name.toLowerCase().includes(query) ||
        u.email.toLowerCase().includes(query) ||
        u.id.toString().includes(query)  // ✅ البحث عبر ID
    );

    renderUsers(filtered);
}

const blockBtn = card.querySelector(".block-btn");
blockBtn.addEventListener("click", () => {
    const isCurrentlyBlocked = u.is_blocked;
    const action = isCurrentlyBlocked ? "فك الحظر عن" : "حظر";

    // إنشاء صندوق التأكيد
    const confirmDiv = document.createElement("div");
    confirmDiv.style.position = "fixed";
    confirmDiv.style.top = "0";
    confirmDiv.style.left = "0";
    confirmDiv.style.width = "100%";
    confirmDiv.style.height = "100%";
    confirmDiv.style.backgroundColor = "rgba(0,0,0,0.5)";
    confirmDiv.style.display = "flex";
    confirmDiv.style.alignItems = "center";
    confirmDiv.style.justifyContent = "center";
    confirmDiv.style.zIndex = "5000";

    const box = document.createElement("div");
    box.style.backgroundColor = "#2c2c2c";
    box.style.padding = "20px";
    box.style.borderRadius = "12px";
    box.style.textAlign = "center";
    box.innerHTML = `
        <p style="margin-bottom:20px; font-size:16px;">هل أنت متأكد أنك تريد ${action} المستخدم ${u.name}؟</p>
        <button id="confirmBtn" style="margin-right:10px; padding:8px 16px; background:#4caf50; color:white; border:none; border-radius:6px;">تأكيد</button>
        <button id="cancelBtn" style="padding:8px 16px; background:#f44336; color:white; border:none; border-radius:6px;">إلغاء</button>
    `;

    confirmDiv.appendChild(box);
    document.body.appendChild(confirmDiv);

    // زر إلغاء
    confirmDiv.querySelector("#cancelBtn").addEventListener("click", () => {
        document.body.removeChild(confirmDiv);
    });

// زر تأكيد
    confirmDiv.querySelector("#confirmBtn").addEventListener("click", async () => {
        try {
            const res = await fetch("/api/block_user", {
                method: "PUT",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ user_id: u.id, block: !u.is_blocked })
            });
            const data = await res.json();
            if (data.error) return showNotification(data.error, "error");

            // تحديث الحالة محليًا
            u.is_blocked = !!data.blocked;
            blockBtn.textContent = u.is_blocked ? "إلغاء الحظر" : "حظر المستخدم";

            showNotification(
                `✅ تم ${u.is_blocked ? "حظر" : "إلغاء الحظر"} المستخدم ${u.name}`,
                "success"
            );

            // لو المستخدم الحالي انحظر → تسجيل خروج
            if (u.id === CURRENT_LOGGED_USER_ID && u.is_blocked) {
                await fetch("/logout");
                window.location.href = "/login"; 
            }

        } catch (err) {
            console.error(err);
            showNotification("⚠️ حدث خطأ أثناء تحديث حالة الحظر", "error");
        } finally {
            // إزالة صندوق التأكيد
            document.body.removeChild(confirmDiv);
        }
    });
});
