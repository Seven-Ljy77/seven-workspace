import { createRouter , createWebHistory } from "vue-router";

import HomeView from "../views/HomeView.vue";
import RegisterView from "../views/RegisterView.vue";
import LoginView from "../views/LoginView.vue";
import UserManageView from "../views/UserManageView.vue";
import NotFoundView from "../views/NotFoundView.vue";

import project_routes from "./project.ts";

let routes = [
    {
        path : "/",
        component : HomeView
    },
    {
        path : "/register",
        component : RegisterView
    },
    {
        path : "/login",
        component : LoginView
    },
    {
        path : "/admin/users",
        component : UserManageView
    },
    {
        path: '/:pathMatch(.*)*',
        component : NotFoundView
    }
]

routes = routes.concat(project_routes)

const router = createRouter({
    history : createWebHistory(),
    routes : routes
})

export default router