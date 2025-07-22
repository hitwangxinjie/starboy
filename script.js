const words = [
    {
        word: "serendipity",
        pronunciation: "/ˌserənˈdɪpəti/",
        definition: "The occurrence and development of events by chance in a happy or beneficial way."
    },
    {
        word: "petrichor",
        pronunciation: "/ˈpeˌtrīkôr/",
        definition: "A pleasant smell that frequently accompanies the first rain after a long period of warm, dry weather."
    },
    {
        word: "ephemeral",
        pronunciation: "/əˈfemərəl/",
        definition: "Lasting for a very short time."
    }
];

let currentWordIndex = 0;

const wordElement = document.getElementById("word");
const pronunciationElement = document.getElementById("pronunciation");
const definitionElement = document.getElementById("definition");
const nextWordButton = document.getElementById("next-word");

function displayWord() {
    const currentWord = words[currentWordIndex];
    wordElement.textContent = currentWord.word;
    pronunciationElement.textContent = currentWord.pronunciation;
    definitionElement.textContent = currentWord.definition;
}

function showNextWord() {
    currentWordIndex = (currentWordIndex + 1) % words.length;
    displayWord();
}

nextWordButton.addEventListener("click", showNextWord);

displayWord();
