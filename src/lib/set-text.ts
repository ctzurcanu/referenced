/** Change an element's text in place: a new text node would make the browser check the styles of the whole page. */
export function setText(el: HTMLElement, text: string) {
	if (el.textContent === text) return;
	if (el.childNodes.length === 1 && el.firstChild instanceof Text) el.firstChild.data = text;
	else el.textContent = text;
}
