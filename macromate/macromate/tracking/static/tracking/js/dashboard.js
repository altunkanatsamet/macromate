function initCampusCalDashboard(config) {
  const state = {
    selectedMealType: null,
    selectedFoodId: null,
    selectedCampusMenuId: null,
    chart: null,
  };

  const byId = (id) => document.getElementById(id);
  const csrfToken = () =>
    (document.cookie.split("; ").find((r) => r.startsWith("csrftoken=")) || "").split("=")[1] || "";

  const showToast = (message, tone = "success") => {
    const toast = document.createElement("div");
    toast.className = `glass animate__animated animate__fadeInRight rounded-xl px-4 py-3 text-sm ${
      tone === "success" ? "border-emerald-200 text-emerald-700" : "border-rose-200 text-rose-700"
    }`;
    toast.textContent = message;
    byId("toast-container").appendChild(toast);
    setTimeout(() => toast.remove(), 2400);
  };

  const pulseButton = (el) => {
    if (!el) return;
    el.classList.add("haptic-tap");
    setTimeout(() => el.classList.remove("haptic-tap"), 140);
  };

  const setLoading = (isLoading) => {
    const modal = byId("mealModal");
    if (!modal) return;
    if (isLoading) modal.classList.add("pointer-events-none", "opacity-80");
    else modal.classList.remove("pointer-events-none", "opacity-80");
  };

  const updateMacroBars = (m) => {
    byId("macroProteinPercent").textContent = `${m.protein}%`;
    byId("macroCarbsPercent").textContent = `${m.carbs}%`;
    byId("macroFatPercent").textContent = `${m.fat}%`;
    byId("macroProteinBar").style.width = `${m.protein}%`;
    byId("macroCarbsBar").style.width = `${m.carbs}%`;
    byId("macroFatBar").style.width = `${m.fat}%`;
  };

  const updateMeals = (meals) => {
    Object.entries(meals).forEach(([key, entries]) => {
      const wrap = byId(`meal-list-${key}`);
      if (!wrap) return;
      wrap.innerHTML = entries.length
        ? entries
            .map(
              (entry) => `
          <div class="flex items-center justify-between rounded-2xl border border-slate-200 bg-white/70 px-4 py-3">
            <div>
              <p class="font-semibold text-slate-900">${entry.food_name}</p>
              <p class="metric text-xs text-slate-500">${entry.amount_gr}g</p>
            </div>
            <p class="metric text-lg font-black text-emerald-600">${entry.calories} kcal</p>
          </div>`
            )
            .join("")
        : '<p class="text-sm text-slate-500">Henuz bir kayit yok.</p>';
    });
  };

  const updateMetrics = (payload) => {
    byId("totalCalories").textContent = payload.totals.calories;
    byId("totalProtein").textContent = `${payload.totals.protein}g`;
    byId("totalCarbs").textContent = `${payload.totals.carbs}g`;
    byId("totalFat").textContent = `${payload.totals.fat}g`;
    byId("goalMetric").textContent = payload.daily_goal;
    byId("remainingCalories").textContent = payload.remaining_calories;
    updateMacroBars(payload.macro_percentages);
    state.chart.data.datasets[0].data = [
      payload.totals.calories,
      Math.max(payload.daily_goal - payload.totals.calories, 0),
    ];
    state.chart.update();
  };

  const openModal = (id) => {
    byId(id).classList.remove("hidden");
    byId(id).classList.add("flex");
  };
  const closeModal = (id) => {
    byId(id).classList.add("hidden");
    byId(id).classList.remove("flex");
  };
  const switchTab = (id) => {
    document.querySelectorAll(".modal-tab").forEach((el) => el.classList.add("hidden"));
    byId(id).classList.remove("hidden");
  };

  const postJson = async (url, body) => {
    const response = await fetch(url, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": csrfToken(),
        "X-Requested-With": "XMLHttpRequest",
      },
      body: JSON.stringify(body),
    });
    return response.json();
  };

  document.addEventListener("click", async (event) => {
    const tapTarget = event.target.closest("button");
    pulseButton(tapTarget);

    const mealBtn = event.target.closest(".open-meal-modal");
    if (mealBtn) {
      state.selectedMealType = mealBtn.dataset.meal;
      state.selectedFoodId = null;
      state.selectedCampusMenuId = null;
      byId("foodSearchInput").value = "";
      byId("searchResults").innerHTML = "";
      byId("amountSection").classList.add("hidden");
      switchTab("foodTab");
      openModal("mealModal");
    }

    const tabBtn = event.target.closest(".modal-tab-btn");
    if (tabBtn) switchTab(tabBtn.dataset.tab);

    const foodResult = event.target.closest(".food-result-btn");
    if (foodResult) {
      state.selectedFoodId = Number(foodResult.dataset.foodId);
      byId("selectedFoodName").textContent = foodResult.dataset.foodName;
      byId("amountSection").classList.remove("hidden");
    }

    const quickBtn = event.target.closest(".quick-package-btn");
    if (quickBtn) {
      setLoading(true);
      const data = await postJson(config.urls.quickPackage, {
        package_id: Number(quickBtn.dataset.packageId),
        meal_type: state.selectedMealType || "OGL",
      });
      setLoading(false);
      if (data.status !== "success") return showToast(data.message || "Islem basarisiz.", "error");
      updateMeals(data.meals);
      updateMetrics(data);
      closeModal("mealModal");
      showToast(data.message);
    }

    const campusBtn = event.target.closest(".campus-menu-btn");
    if (campusBtn) {
      state.selectedCampusMenuId = Number(campusBtn.dataset.campusId);
      state.selectedMealType = campusBtn.dataset.meal || state.selectedMealType;
      showToast("Kampus menusu secildi.");
    }

    const nudgeBtn = event.target.closest(".nudge-btn");
    if (nudgeBtn) {
      const data = await postJson(`/tracking/nudge/${nudgeBtn.dataset.userId}/`, {});
      showToast(data.message || "Durtuldu!", data.status === "success" ? "success" : "error");
    }
  });

  byId("foodSearchInput").addEventListener("input", async (event) => {
    const query = event.target.value.trim();
    if (query.length < 2) {
      byId("searchResults").innerHTML = "";
      return;
    }
    const response = await fetch(`${config.urls.searchFood}?q=${encodeURIComponent(query)}`);
    const data = await response.json();
    byId("searchResults").innerHTML =
      data.results
        .map(
          (item) => `
        <button class="food-result-btn w-full rounded-xl border border-slate-200 bg-white/80 px-4 py-3 text-left transition-all duration-500 hover:scale-[1.02]" data-food-id="${item.id}" data-food-name="${item.name}">
          <p class="font-semibold text-slate-900">${item.name}</p>
          <p class="metric text-xs text-slate-500">${item.calories} kcal / 100g</p>
        </button>`
        )
        .join("") || '<p class="text-sm text-slate-500">Sonuc bulunamadi.</p>';
  });

  byId("saveMealBtn").addEventListener("click", async () => {
    if (!state.selectedFoodId || !state.selectedMealType) return;
    setLoading(true);
    const data = await postJson(config.urls.addMeal, {
      food_id: state.selectedFoodId,
      meal_type: state.selectedMealType,
      amount_gr: Number(byId("amountInput").value || 100),
    });
    setLoading(false);
    if (data.status !== "success") return showToast(data.message || "Kayit eklenemedi.", "error");
    updateMeals(data.meals);
    updateMetrics(data);
    closeModal("mealModal");
    showToast(data.message);
  });

  byId("campusQuickEatBtn").addEventListener("click", async () => {
    if (!state.selectedCampusMenuId) return showToast("Once kampus menusu sec.", "error");
    setLoading(true);
    const data = await postJson(config.urls.campusAdd, {
      campus_menu_id: state.selectedCampusMenuId,
      meal_type: state.selectedMealType || "OGL",
    });
    setLoading(false);
    if (data.status !== "success") return showToast(data.message || "Kampus kaydi eklenemedi.", "error");
    updateMeals(data.meals);
    updateMetrics(data);
    closeModal("mealModal");
    showToast(data.message);
  });

  byId("openGoalModalBtn").addEventListener("click", () => openModal("goalModal"));
  byId("closeGoalModalBtn").addEventListener("click", () => closeModal("goalModal"));
  byId("closeMealModalBtn").addEventListener("click", () => closeModal("mealModal"));

  byId("saveGoalBtn").addEventListener("click", async () => {
    pulseButton(byId("saveGoalBtn"));
    const data = await postJson(config.urls.updateGoal, {
      daily_goal: Number(byId("goalInput").value || 0),
    });
    if (data.status !== "success") return showToast(data.message || "Hedef guncellenemedi.", "error");
    updateMetrics(data);
    closeModal("goalModal");
    showToast(data.message);
  });

  updateMacroBars(config.initialMacro);
  const ringCtx = byId("calorieRing").getContext("2d");
  state.chart = new Chart(ringCtx, {
    type: "doughnut",
    data: {
      labels: ["Alinan", "Kalan"],
      datasets: [
        {
          data: [config.initialTotals.calories, config.initialTotals.remaining],
          backgroundColor: ["#10b981", "#06b6d4"],
          borderWidth: 0,
          hoverOffset: 6,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: "80%",
      plugins: { legend: { display: false } },
    },
  });

  const weeklyCtx = byId("weeklyTrendChart");
  if (weeklyCtx && config.weeklyLogs) {
    new Chart(weeklyCtx.getContext("2d"), {
      type: "line",
      data: {
        labels: config.weeklyLogs.labels,
        datasets: [
          {
            label: "Kalori",
            data: config.weeklyLogs.calories,
            borderColor: "#10b981",
            backgroundColor: "rgba(16, 185, 129, 0.14)",
            fill: true,
            tension: 0.35,
            pointRadius: 3,
          },
          {
            label: "Hedef",
            data: config.weeklyLogs.goals,
            borderColor: "#06b6d4",
            borderDash: [6, 6],
            pointRadius: 0,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: {
          y: { grid: { color: "rgba(148,163,184,0.2)" }, ticks: { color: "#64748b" } },
          x: { grid: { display: false }, ticks: { color: "#64748b" } },
        },
      },
    });
  }
}
