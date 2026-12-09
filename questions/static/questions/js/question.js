const answers = document.getElementById("answers");
const centrifuge = new Centrifuge(answers.dataset.centrifugoUrl, {token: answers.dataset.centrifugoToken});
const subscription = centrifuge.newSubscription(answers.dataset.channel);

subscription.on("publication", async (ctx) => {
    document.getElementById("answers-count").textContent = ctx.data.answers_count;
    if (document.getElementById(`answer-${ctx.data.answer_id}`)) {
        return;
    }
    if (answers.dataset.page !== "1") {
        alert("На этот вопрос пришёл новый ответ.");
        return;
    }

    const response = await fetch(ctx.data.card_url);
    if (!response.ok) {
        return;
    }
    document.getElementById("no-answers")?.remove();
    answers.insertAdjacentHTML("beforeend", await response.text());
});

window.addEventListener("beforeunload", () => centrifuge.disconnect());

subscription.subscribe();
centrifuge.connect();