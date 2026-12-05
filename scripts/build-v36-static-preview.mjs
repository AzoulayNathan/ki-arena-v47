import fs from 'fs';
globalThis.localStorage={getItem(){return null;},setItem(){}};
globalThis.document={baseURI:'http://localhost:4173/',addEventListener(){}};
const {homeMarkup}=await import('../src/v15/home.js');
const {navbarMarkup}=await import('../src/v33/navbar.js');
const home=homeMarkup({});
fs.writeFileSync('/mnt/data/ki_v36_home_markup.html',`<div class="a-app"><header class="a-header v33-header">${navbarMarkup('home')}<div class="a-header-tools"><button class="a-button icon">⚙</button></div></header><main class="a-main">${home}</main></div>`);
console.log('saved markup',home.length);
