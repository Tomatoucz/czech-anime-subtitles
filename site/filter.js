const search = document.querySelector("#search");
const year = document.querySelector("#year");
const status = document.querySelector("#status");
const rows = Array.from(document.querySelectorAll(".catalog-table tbody tr"));
const byTitle = new Intl.Collator("cs", { sensitivity: "base" });
rows.sort((left, right) => byTitle.compare(left.dataset.title, right.dataset.title));
for (const row of rows) {
  row.parentElement.append(row);
}
const empty = document.querySelector("#empty");
const normalize = (value) => value.normalize("NFD").replace(/\p{M}/gu, "").toLocaleLowerCase("cs");

function filter() {
  const tokens = normalize(search.value).trim().split(/\s+/);
  for (const row of rows) {
    const matchesText = tokens.every((token) => normalize(row.dataset.search).includes(token));
    const matchesYear = !year.value || row.dataset.year === year.value;
    const matchesStatus = !status.value || row.dataset.status === status.value;
    row.hidden = !(matchesText && matchesYear && matchesStatus);
  }
  empty.hidden = rows.some((row) => !row.hidden);
}

search.addEventListener("input", filter);
year.addEventListener("change", filter);
status.addEventListener("change", filter);
