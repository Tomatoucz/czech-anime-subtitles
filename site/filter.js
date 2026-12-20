const search = document.querySelector("#search");
const year = document.querySelector("#year");
const status = document.querySelector("#status");
const cards = Array.from(document.querySelectorAll("article[data-search]"));
const empty = document.querySelector("#empty");
const normalize = (value) => value.normalize("NFD").replace(/\p{M}/gu, "").toLocaleLowerCase("cs");

function filter() {
  const tokens = normalize(search.value).trim().split(/\s+/);
  for (const card of cards) {
    const matchesText = tokens.every((token) => normalize(card.dataset.search).includes(token));
    const matchesYear = !year.value || card.dataset.year === year.value;
    const matchesStatus = !status.value || card.dataset.status === status.value;
    card.hidden = !(matchesText && matchesYear && matchesStatus);
  }
  empty.hidden = cards.some((card) => !card.hidden);
}

search.addEventListener("input", filter);
year.addEventListener("change", filter);
status.addEventListener("change", filter);
