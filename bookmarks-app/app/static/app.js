// The parts of the page we will change.
const list = document.getElementById("bookmark-list");
const form = document.getElementById("add-form");
const titleInput = document.getElementById("title");
const urlInput = document.getElementById("url");
const message = document.getElementById("message");

// 1. Ask the API for all bookmarks and show them.
async function loadBookmarks() {
  const response = await fetch("/bookmarks");
  const bookmarks = await response.json();

  list.innerHTML = "";
  for (const bookmark of bookmarks) {
    list.appendChild(makeListItem(bookmark));
  }
}

// 2. Build one <li> for a bookmark: a link plus a Delete button.
function makeListItem(bookmark) {
  const item = document.createElement("li");

  const link = document.createElement("a");
  link.href = bookmark.url;
  link.textContent = bookmark.title;
  link.target = "_blank";

  const button = document.createElement("button");
  button.textContent = "Delete";
  button.className = "delete";
  button.addEventListener("click", () => deleteBookmark(bookmark.id));

  item.appendChild(link);
  item.appendChild(button);
  return item;
}

// 3. When the form is submitted, send a POST to the API.
form.addEventListener("submit", async (event) => {
  event.preventDefault(); // stop the browser reloading the page

  const response = await fetch("/bookmarks", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ title: titleInput.value, url: urlInput.value }),
  });

  if (response.status === 201) {
    message.textContent = "";
    form.reset();
    loadBookmarks();
  } else {
    message.textContent = "Could not save that bookmark. Check the URL.";
  }
});

// 4. Delete one bookmark, then refresh the list.
async function deleteBookmark(id) {
  await fetch(`/bookmarks/${id}`, { method: "DELETE" });
  loadBookmarks();
}

// Show the bookmarks as soon as the page opens.
loadBookmarks();