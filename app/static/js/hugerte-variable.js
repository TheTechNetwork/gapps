/*
HugeRTE plugin that shows template variables such as {organization} as labels
and turns them back into plain text when the content is read. It replaces the
unmaintained tinymce-variable package.

Options: variable_mapper (object of name to label), variable_prefix, variable_suffix
*/
hugerte.PluginManager.add('variable', (editor) => {
  const attribute = 'data-original-variable';

  editor.options.register('variable_mapper', { processor: 'object', default: {} });
  editor.options.register('variable_prefix', { processor: 'string', default: '{{' });
  editor.options.register('variable_suffix', { processor: 'string', default: '}}' });

  const mapper = editor.options.get('variable_mapper');
  const prefix = editor.options.get('variable_prefix');
  const suffix = editor.options.get('variable_suffix');
  const escapeRegex = (value) => value.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  const pattern = new RegExp(`${escapeRegex(prefix)}([a-z. _]*)${escapeRegex(suffix)}`, 'g');

  function createLabel(text) {
    const name = text.replace(/[^a-zA-Z._]/g, '');
    const label = editor.getDoc().createElement('span');
    label.className = 'variable';
    label.setAttribute(attribute, prefix + name + suffix);
    label.setAttribute('contenteditable', 'false');
    // textContent, so that a label can never add markup to the document
    label.textContent = Object.hasOwn(mapper, name) ? mapper[name] : name;
    return label;
  }

  function showLabels() {
    const body = editor.getBody();
    if (!body) {
      return;
    }
    const doc = editor.getDoc();
    const walker = doc.createTreeWalker(body, NodeFilter.SHOW_TEXT);
    const nodes = [];
    while (walker.nextNode()) {
      if (walker.currentNode.nodeValue.search(pattern) !== -1) {
        nodes.push(walker.currentNode);
      }
    }
    nodes.forEach((node) => {
      const fragment = doc.createDocumentFragment();
      const text = node.nodeValue;
      let position = 0;
      let after = null;
      for (const match of text.matchAll(pattern)) {
        fragment.append(text.slice(position, match.index), createLabel(match[0]));
        position = match.index + match[0].length;
      }
      after = doc.createTextNode(text.slice(position));
      fragment.append(after);
      const hadCursor = editor.selection.getRng().startContainer === node;
      node.replaceWith(fragment);
      if (hadCursor) {
        editor.selection.setCursorLocation(after, 0);
      }
    });
  }

  function showText() {
    editor.getBody().querySelectorAll(`[${attribute}]`).forEach((label) => {
      label.replaceWith(label.getAttribute(attribute));
    });
  }

  editor.on('NodeChange keyup', showLabels);
  editor.on('BeforeGetContent', (event) => (event.format === 'raw' ? showLabels() : showText()));
});
