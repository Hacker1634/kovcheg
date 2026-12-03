const illustration = new URL("./media/economy-cube.webp", import.meta.url);

export function showWinterOpening(host, state, enter) {
  const root = document.documentElement;
  root.classList.add("winter-gate");
  host.innerHTML = `
    <section class="winter-cover economy-cover" aria-labelledby="economy-cover-title">
      <div class="economy-cover-content">
        <img class="economy-cover-art" src="${illustration}" alt="Грустный белый куб разбирается с расчётами">
        <div class="economy-cover-copy">
          <h1 id="economy-cover-title">Не справляемся с экономикой!</h1>
          <p>Релиз совсем скоро...</p>
        </div>
      </div>
      ${state.owner === true && enter ? '<button type="button" class="winter-cover-owner">Вход администратора</button>' : ''}
    </section>`;
  host.querySelector(".winter-cover-owner")?.addEventListener("click", () => {
    host.replaceChildren();
    root.classList.remove("winter-gate");
    enter();
  }, {once: true});
}
