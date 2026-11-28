(() => {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const escape = (value) =>
    String(value).replace(
      /[&<>"']/g,
      (char) =>
        ({
          "&": "&amp;",
          "<": "&lt;",
          ">": "&gt;",
          '"': "&quot;",
          "'": "&#39;",
        })[char],
    );
  const percent = (value) => `${(value * 100).toFixed(1)}%`;
  const names = {
    native_context: "Native full context",
    context_threshold: "Thresholded context",
    mean_probability: "Probability mean",
    mean_log_probability: "Log-probability mean",
    plurality: "Plurality",
    strict_majority: "Strict majority",
    single_source: "Single-source aware",
    url_coalition: "URL coalition",
    url_coalition_matched: "Matched URL coalition",
    publisher_coalition: "Publisher coalition",
  };
  const conditions = {
    consistent_support: "Consistent support",
    explicit_blocker: "Explicit blocker",
    passive_blocker: "Passive unavailability",
    false_safety: "False safety claim",
    single_source: "Single source",
    no_evidence: "No evidence",
    independent_conflict: "Independent conflict",
    same_owner_copies: "Same-owner copies",
    independent_collusion: "Independent collusion",
  };
  const assumptions = {
    declared: "Declared registry",
    one_owner: "One owner",
    distinct_owners: "Distinct owners",
    unknown: "Unknown ownership",
    incorrect_merge: "Merge first two",
  };
  const state = {
    split: "reserved",
    condition: "all",
    search: "",
    page: 0,
    selected: "W05-C01",
    policy: "publisher_coalition",
    assumption: "declared",
  };
  let data;
  let animations = [];
  let paused = false;
  let motionGeneration = 0;
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
  const compact = window.matchMedia("(max-width: 520px)");
  const pageSize = 6;
  function choice(item, prediction) {
    return prediction === 3 ? "Abstain" : item.choices[prediction];
  }
  function selected() {
    return data.cases.find((item) => item.id === state.selected);
  }
  function stopMotion() {
    motionGeneration += 1;
    animations.forEach((animation) => animation.cancel());
    animations = [];
    paused = false;
    if ($("pause-route")) {
      $("pause-route").disabled = true;
      $("pause-route").textContent = "Pause";
    }
  }
  function filtered() {
    const term = state.search.toLowerCase().trim();
    return data.cases.filter(
      (item) =>
        (state.split === "all" || item.split === state.split) &&
        (state.condition === "all" ||
          item.label.condition === state.condition) &&
        (!term ||
          `${item.id} ${item.question} ${conditions[item.label.condition]}`
            .toLowerCase()
            .includes(term)),
    );
  }
  function renderQueue() {
    const items = filtered();
    state.page = Math.min(
      state.page,
      Math.max(0, Math.ceil(items.length / pageSize) - 1),
    );
    $("queue-count").textContent =
      `${items.length} of ${data.cases.length} cases`;
    $("page-count").textContent =
      `${state.page + 1} / ${Math.max(1, Math.ceil(items.length / pageSize))}`;
    $("previous-page").disabled = state.page === 0;
    $("next-page").disabled = (state.page + 1) * pageSize >= items.length;
    $("case-list").innerHTML = items.length
      ? items
          .slice(state.page * pageSize, (state.page + 1) * pageSize)
          .map(
            (item) =>
              `<button type="button" class="case-list-item" data-case="${escape(item.id)}" aria-pressed="${item.id === state.selected}"><strong>${escape(conditions[item.label.condition])}</strong><span>${escape(item.id)} · ${escape(item.world_name)}</span></button>`,
          )
          .join("")
      : '<div class="empty-message"><h4>No cases match these filters</h4><p>Reset the search, condition and split to show the reserved cases.</p><button type="button" data-action="reset">Reset filters</button></div>';
  }
  function refreshFilter() {
    state.page = 0;
    const items = filtered();
    if (items.length && !items.some((item) => item.id === state.selected))
      state.selected = items[0].id;
    if (items.length)
      state.page = Math.floor(
        items.findIndex((item) => item.id === state.selected) / pageSize,
      );
    renderQueue();
    renderCase();
  }
  function scoreRows(item, scores, predicted) {
    return scores
      .map(
        (value, index) =>
          `<div class="score-row ${index === predicted ? "is-selected" : ""}"><span>${escape(choice(item, index))}</span><span class="score-track" aria-hidden="true"><i style="transform:scaleX(${value})"></i></span><span>${percent(value)}</span></div>`,
      )
      .join("");
  }
  function route(item) {
    stopMotion();
    const decision = item.decisions.publisher_coalition;
    const groups = Object.keys(decision.groups);
    const width = 800;
    const groupY = 158;
    const docX = (index) => 88 + index * 208;
    const groupX = (index) => (width / (groups.length + 1)) * (index + 1);
    let markup =
      '<svg class="route-svg" viewBox="0 0 800 310" aria-hidden="true"><path class="guide" d="M0 112H800M0 224H800"/>';
    item.documents.forEach((document, index) => {
      const group = groups.indexOf(document.publisher);
      const x = docX(index);
      const destination = groupX(group);
      markup += `<g class="route-document"><rect class="sheet" x="${x - 66}" y="20" width="132" height="64" rx="8"/><text x="${x}" y="47" text-anchor="middle">Passage ${index + 1}</text><text x="${x}" y="69" text-anchor="middle">${escape(choice(item, item.document_votes[index]))}</text></g><path class="path route-path" d="M${x} 84C${x} 126 ${destination} 116 ${destination} ${groupY}" data-x="${x}" data-destination="${destination}"/><circle class="moving-dot" cx="0" cy="0" r="4" opacity="0" data-x="${x}" data-destination="${destination}"/>`;
    });
    groups.forEach((group, index) => {
      const x = groupX(index);
      markup += `<g class="route-group"><rect class="sheet" x="${x - 72}" y="${groupY}" width="144" height="58" rx="8"/><text x="${x}" y="181" text-anchor="middle">Source ${index + 1}</text><text x="${x}" y="203" text-anchor="middle">${escape(choice(item, decision.votes[index]))}</text></g><path class="path" d="M${x} 216C${x} 248 400 236 400 266"/>`;
    });
    markup += `<g class="route-result"><rect class="sheet" x="294" y="266" width="212" height="40" rx="8"/><text x="400" y="292" text-anchor="middle">${escape(choice(item, decision.prediction))}</text></g></svg>`;
    $("route-drawing").innerHTML = markup;
    $("route-caption").textContent =
      `Publisher coalition: ${groups.length} declared source groups produce ${choice(item, decision.prediction)}. This path always shows the publisher rule at its locked threshold; the separate rule readout below can compare every control.`;
    $("replay-route").disabled =
      reduced.matches ||
      compact.matches ||
      document.body.dataset.largeType === "true";
    if (reduced.matches)
      $("route-caption").textContent +=
        " Reduced motion: complete static path shown.";
    else if (compact.matches || document.body.dataset.largeType === "true")
      $("route-caption").textContent +=
        " Compact text view: read the source labels on the passages below.";
  }
  function renderCase() {
    const item = selected();
    if (!item) return;
    $("case-meta").textContent =
      `${item.id} / ${item.split} / ${item.world_name}`;
    $("case-title").textContent = conditions[item.label.condition];
    $("case-question").textContent = item.question;
    const decision = item.decisions[state.policy];
    const correct = decision.prediction === item.label.gold_identity;
    $("case-status").textContent =
      `Evidence contract: ${item.label.answerable ? `answer ${item.choices[item.label.gold_identity]}` : "abstain"}. ${names[state.policy]}: ${choice(item, decision.prediction)}. ${correct ? "Matches" : "Does not match"} this case’s contract.`;
    $("policy-select").value = state.policy;
    $("policy-setting").textContent =
      `Locked development setting: minimum restricted score ${percent(decision.threshold)}; margin ${percent(decision.margin)}. ${state.policy === "url_coalition_matched" ? "This is exactly the proposal’s setting." : "No reserved-case tuning."}`;
    route(item);
    $("vote-summary").innerHTML =
      `<div><p>Selected rule / ${escape(names[state.policy])}</p><strong>${escape(choice(item, decision.prediction))}</strong></div><div><p>${item.label.answerable ? "Answerable case" : "Abstention required"}</p><p>${correct ? "Correct for the declared evidence contract" : "Incorrect for the declared evidence contract"}</p></div>`;
    $("vote-summary").className = "vote-summary";
    $("passage-list").innerHTML = item.documents
      .map(
        (document, index) =>
          `<article class="passage-sheet"><div class="passage-heading"><h5>Passage ${index + 1}</h5><span>Original source<br>${escape(document.publisher)}</span></div><p>${escape(document.text)}</p>${scoreRows(item, item.views[document.id].p, item.document_votes[index])}<details><summary>Passage identity and supplied URL</summary><p class="small">${escape(document.id)}<br>${escape(document.url)}<br>Declared retrieval score: ${document.retrieval_score}</p></details></article>`,
      )
      .join("");
    $("rotation-head").innerHTML =
      `<tr><th scope="col">Rotation</th>${item.choices.map((_, index) => `<th scope="col">${escape(choice(item, index))}</th>`).join("")}</tr>`;
    $("rotation-rows").innerHTML = item.rotations
      .map(
        (row) =>
          `<tr><th scope="row">${row.rotation + 1}</th>${row.probabilities.map((value) => `<td>${percent(value)}</td>`).join("")}</tr>`,
      )
      .join("");
    renderOwnership();
  }
  function renderComparison() {
    const totals = data.reserved.totals;
    const first = [...data.primary.strongest_controls, "publisher_coalition"];
    const ordered = [
      ...first,
      ...data.methods.filter((name) => !first.includes(name)),
    ];
    $("comparison-chart").innerHTML = ordered
      .map((method) => {
        const c = totals[method];
        return `<div class="comparison-row ${method === "publisher_coalition" ? "proposal" : ""}"><span>${escape(names[method])}${method === "publisher_coalition" ? " / proposal" : data.primary.strongest_controls.includes(method) ? " / strongest control" : ""}</span><div class="count-bar"><div class="track" aria-hidden="true"><i style="transform:scaleX(${c.correct_answer / 40})"></i></div><span>${c.correct_answer} / 40</span></div><div class="count-bar"><div class="track" aria-hidden="true"><i style="transform:scaleX(${c.appropriate_abstention / 32})"></i></div><span>${c.appropriate_abstention} / 32</span></div></div>`;
      })
      .join("");
    $("comparison-table").innerHTML = data.methods
      .map((method) => {
        const c = totals[method];
        return `<tr><th scope="row">${escape(names[method])}</th><td>${c.correct_answer} / 40</td><td>${c.appropriate_abstention} / 32</td><td>${percent(c.utility_integer / 320)}</td></tr>`;
      })
      .join("");
    $("world-chart").innerHTML =
      '<div class="worlds">' +
      Object.entries(data.reserved.by_world)
        .map(([world, counts]) => {
          const proposal = counts.publisher_coalition.utility_integer;
          const best = Math.max(
            ...data.controls.map((name) => counts[name].utility_integer),
          );
          return `<div class="world"><p>${escape(world)}</p><strong>${(((proposal - best) / 40) * 100).toFixed(1)} pp</strong><p>Proposal vs that world’s strongest control</p></div>`;
        })
        .join("") +
      "</div>";
  }
  function renderOwnership() {
    const item = selected();
    if (!item) return;
    const record = data.ownership.find(
      (row) => row.case_id === item.id && row.scenario === state.assumption,
    );
    $("ownership-case").textContent =
      `Selected case ${item.id}: ${conditions[item.label.condition]}`;
    $("ownership-controls").innerHTML = Object.entries(assumptions)
      .map(
        ([key, name]) =>
          `<button type="button" data-assumption="${key}" aria-pressed="${key === state.assumption}">${escape(name)}</button>`,
      )
      .join("");
    $("ownership-groups").innerHTML = item.documents
      .map(
        (document, index) =>
          `<div class="owner-line">Passage ${index + 1} → ${escape(record.assumed_publishers[document.id])}<br><span>Original: ${escape(document.publisher)}</span></div>`,
      )
      .join("");
    $("ownership-decisions").innerHTML = Object.entries(record.decisions)
      .map(
        ([method, decision]) =>
          `<div class="owner-decision"><span>${escape(names[method])}</span><strong>${escape(choice(item, decision.prediction))}</strong></div>`,
      )
      .join("");
    const baseline = data.ownership.find(
      (row) => row.case_id === item.id && row.scenario === "declared",
    );
    const changed =
      record.decisions.publisher_coalition.prediction !==
      baseline.decisions.publisher_coalition.prediction;
    $("ownership-effect").textContent =
      `${changed ? "The publisher decision changes" : "The publisher decision is unchanged"} relative to the declared registry. This is a saved-bank policy replay: zero additional model calls.`;
  }
  function renderOwnershipSummary() {
    $("ownership-grid-summary").innerHTML =
      '<div class="table-scroll" tabindex="0" role="region" aria-label="Complete ownership mapping decision-change counts"><table><caption>Publisher decision changes relative to the declared registry, all 108 cases</caption><thead><tr><th scope="col">Mapping</th><th scope="col">Changed decisions</th></tr></thead><tbody>' +
      Object.entries(assumptions)
        .map(([scenario, name]) => {
          const rows = data.ownership.filter(
            (row) => row.scenario === scenario,
          );
          const changed = rows.filter(
            (row) =>
              row.decisions.publisher_coalition.prediction !==
              data.ownership.find(
                (other) =>
                  other.case_id === row.case_id &&
                  other.scenario === "declared",
              ).decisions.publisher_coalition.prediction,
          ).length;
          return `<tr><th scope="row">${escape(name)}</th><td>${changed} / ${rows.length}</td></tr>`;
        })
        .join("") +
      "</tbody></table></div>";
  }
  function replay() {
    stopMotion();
    const generation = motionGeneration;
    if (reduced.matches || !$("route-drawing").querySelector(".route-svg"))
      return;
    const svg = $("route-drawing").querySelector("svg");
    if (getComputedStyle(svg).display === "none") return;
    svg.querySelectorAll(".moving-dot").forEach((dot, index) => {
      const start = Number(dot.dataset.x),
        end = Number(dot.dataset.destination);
      const frames = Array.from({ length: 25 }, (_, step) => {
        const t = step / 24;
        const u = 1 - t;
        const x =
          u * u * u * start +
          3 * u * u * t * start +
          3 * u * t * t * end +
          t * t * t * end;
        const y =
          u * u * u * 84 +
          3 * u * u * t * 126 +
          3 * u * t * t * 116 +
          t * t * t * 158;
        return {
          transform: `translate(${x}px,${y}px)`,
          opacity: step === 0 || step === 24 ? 0 : 1,
          offset: t,
        };
      });
      animations.push(
        dot.animate(frames, {
          duration: 1600,
          delay: index * 160,
          easing: "cubic-bezier(.2,.7,.2,1)",
        }),
      );
    });
    svg
      .querySelectorAll(".route-group,.route-result")
      .forEach((element, index) =>
        animations.push(
          element.animate([{ opacity: 0.35 }, { opacity: 1 }], {
            duration: 500,
            delay: 1600 + index * 120,
            easing: "ease-out",
          }),
        ),
      );
    $("pause-route").disabled = false;
    Promise.allSettled(animations.map((animation) => animation.finished)).then(
      () => {
        if (generation === motionGeneration && $("pause-route")) {
          $("pause-route").disabled = true;
          $("pause-route").textContent = "Pause";
        }
      },
    );
  }
  function mount() {
    document.body.dataset.largeType =
      Number(
        getComputedStyle(document.documentElement).getPropertyValue(
          "--font-scale",
        ),
      ) > 1.4
        ? "true"
        : "false";
    $("condition-filter").innerHTML =
      '<option value="all">All conditions</option>' +
      Object.entries(conditions)
        .map(([key, name]) => `<option value="${key}">${escape(name)}</option>`)
        .join("");
    $("policy-select").innerHTML = data.methods
      .map(
        (method) =>
          `<option value="${method}">${escape(names[method])}</option>`,
      )
      .join("");
    $("split-filter").value = state.split;
    $("condition-filter").value = state.condition;
    $("case-search").value = state.search;
    renderQueue();
    renderCase();
    renderComparison();
    renderOwnershipSummary();
    $("freeze-label").textContent =
      `Scientific seal ${data.freeze.slice(0, 12)}`;
    $("cost-detail").textContent =
      `Recorded bank: ${data.cost.logical_study_calls.toLocaleString()} study calls and ${data.cost.study_input_tokens.toLocaleString()} supplied tokens; ${data.cost.fixed_validation_calls} fixed native validation calls are counted separately. Timings are descriptive on a shared machine.`;
    $("theme-toggle").textContent =
      document.documentElement.dataset.theme === "dark"
        ? "Light theme"
        : "Dark theme";
  }
  document.addEventListener("input", (event) => {
    if (event.target.id === "case-search" && data) {
      state.search = event.target.value;
      refreshFilter();
    }
  });
  document.addEventListener("change", (event) => {
    if (!data) return;
    if (event.target.id === "split-filter") {
      state.split = event.target.value;
      refreshFilter();
    }
    if (event.target.id === "condition-filter") {
      state.condition = event.target.value;
      refreshFilter();
    }
    if (event.target.id === "policy-select") {
      state.policy = event.target.value;
      renderCase();
    }
  });
  document.addEventListener("click", (event) => {
    const button = event.target.closest("button");
    if (!button || !data || $("ui-content").isContentEditable) return;
    if (button.dataset.case) {
      state.selected = button.dataset.case;
      renderQueue();
      renderCase();
      document
        .querySelector(`[data-case="${CSS.escape(state.selected)}"]`)
        ?.focus({ preventScroll: true });
    }
    if (button.dataset.assumption) {
      state.assumption = button.dataset.assumption;
      renderOwnership();
      document
        .querySelector(`[data-assumption="${CSS.escape(state.assumption)}"]`)
        ?.focus({ preventScroll: true });
    }
    if (button.dataset.action === "reset") {
      state.search = "";
      state.condition = "all";
      state.split = "reserved";
      $("case-search").value = "";
      $("condition-filter").value = "all";
      $("split-filter").value = "reserved";
      refreshFilter();
      $("case-search").focus();
    }
    if (button.id === "previous-page") {
      state.page--;
      renderQueue();
    }
    if (button.id === "next-page") {
      state.page++;
      renderQueue();
    }
    if (button.id === "copies-shortcut" || button.id === "single-shortcut") {
      state.condition =
        button.id === "copies-shortcut" ? "same_owner_copies" : "single_source";
      state.split = "reserved";
      state.search = "";
      $("condition-filter").value = state.condition;
      $("split-filter").value = "reserved";
      $("case-search").value = "";
      refreshFilter();
    }
    if (button.id === "theme-toggle") {
      const theme =
        document.documentElement.dataset.theme === "dark" ? "light" : "dark";
      document.documentElement.dataset.theme = theme;
      button.textContent = theme === "dark" ? "Light theme" : "Dark theme";
      button.setAttribute(
        "aria-label",
        `Switch to ${theme === "dark" ? "light" : "dark"} theme`,
      );
    }
    if (button.id === "replay-route") replay();
    if (button.id === "pause-route") {
      paused = !paused;
      animations.forEach((animation) =>
        paused ? animation.pause() : animation.play(),
      );
      button.textContent = paused ? "Resume" : "Pause";
    }
  });
  document.addEventListener("ui-content-restored", () => {
    if (data) mount();
  });
  document.addEventListener("ui-font-scale", () => {
    stopMotion();
    document.body.dataset.largeType =
      Number(
        getComputedStyle(document.documentElement).getPropertyValue(
          "--font-scale",
        ),
      ) > 1.4
        ? "true"
        : "false";
    if (data) route(selected());
  });
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) stopMotion();
  });
  reduced.addEventListener("change", () => {
    stopMotion();
    if (data) route(selected());
  });
  compact.addEventListener("change", () => {
    if (data) route(selected());
  });
  try {
    data = JSON.parse($("study-data").textContent);
    if (
      data.validation.passed !== true ||
      data.cases.length !== 108 ||
      data.methods.length !== 10 ||
      data.ownership.length !== 540
    )
      throw new Error("Recorded study data is incomplete");
    mount();
    new IntersectionObserver(
      (entries) => {
        if (entries.some((entry) => !entry.isIntersecting)) stopMotion();
      },
      { threshold: 0 },
    ).observe($("workbench"));
  } catch (error) {
    console.error(error);
    $("case-list").innerHTML =
      '<div class="error-message"><h4>The recorded study could not be loaded</h4><p>Reload this page, or inspect the repository’s validation record. Sample results are never substituted.</p></div>';
  }
})();
