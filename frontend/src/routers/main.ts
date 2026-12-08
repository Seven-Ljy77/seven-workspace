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
        component : RegisterView
    },
    {
        path : "/login",
        component : LoginView
    },
    {
        path : "/admin/users",
        component : AdminUserManageView
    },
    {
        path: '/:pathMatch(.*)*',
        component : NotFoundView
    },
    {
        path : "/admin",
        component : AdminHomeView
    }
]

routes = routes.concat(project_routes)
routes = routes.concat(note_routes)
routes = routes.concat(essay_routes)

const router = createRouter({
    history : createWebHistory(),
    routes : routes
})

export default router