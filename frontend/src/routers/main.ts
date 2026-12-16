import { createRouter , createWebHistory } from "vue-router";

import HomeView from "../views/HomeView.vue";
import RegisterView from "../views/RegisterView.vue";
import LoginView from "../views/LoginView.vue";
import AdminUserManageView from "../views/AdminUserManageView.vue";
import NotFoundView from "../views/NotFoundView.vue";
import AdminHomeView from "../views/AdminHomeView.vue";

import project_routes from "./project.ts";
import note_routes from "./note.ts"
import essay_routes from "./essay.ts"

let routes = [
    {
        path : "/",
        component : HomeView
    },
    {
        path : "/register",
        component : RegisterView,
        meta : { title : "注册" }
    },
    {
        path : "/login",
        component : LoginView,
        meta : { title : "登录" }
    },
    {
        path : "/admin/users",
        component : AdminUserManageView,
        meta : { title : "用户管理" }
    },
    {
        path: '/:pathMatch(.*)*',
        component : NotFoundView,
        meta : { title : "404" }
    },
    {
        path : "/admin",
        component : AdminHomeView,
        meta : { title : "后台管理" }
    }
]

routes = routes.concat(project_routes)
routes = routes.concat(note_routes)
routes = routes.concat(essay_routes)

const router = createRouter({
    history : createWebHistory(),
    routes : routes
})

router.afterEach((to) => {
    const title = to.meta.title as string | undefined
    document.title = title ? `${title} · Seven's Workspace` : "Seven's Workspace"
})

export default router