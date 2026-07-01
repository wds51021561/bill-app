import { createApp } from "vue";
import App from "./App.vue";
import { router } from "./common/router";
import ArcoVue from "@arco-design/web-vue";
import "@arco-design/web-vue/dist/arco.css";
import ArcoVueIcon from "@arco-design/web-vue/es/icon";
import "@renderer/assets/css/common.css";

createApp(App).use(router).use(ArcoVue).use(ArcoVueIcon).mount("#app");

document.body.setAttribute("arco-theme", "dark");
