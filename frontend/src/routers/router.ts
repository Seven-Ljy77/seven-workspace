import { createRouter , createWebHistory } from "vue-router";

import HomeView from "../views/HomeView.vue";
import ProjectListView from "../views/ProjectListView.vue";
import ProjectDetailView from "../views/ProjectDetailView.vue";
import RegisterView from "../views/RegisterView.vue";
import LoginView from "../views/LoginView.vue";
import AdminProjectListView from "../views/AdminProjectListView.vue";
import ProjectCreateView from "../views/ProjectCreateView.vue";
import ProjectEditView from "../views/ProjectEditView.vue";
import TechTagManageView from "../views/TechTagManageView.vue";
import UserManageView from "../views/UserManageView.vue";
import NotFoundView from "../views/NotFoundView.vue";

const router = createRouter({
    history : createWebHistory(),
    routes : [
        {
            path : "/",
            component : HomeView
        },
        {
            path : "/projects",
            component : ProjectListView
        },
        {
            path : "/projects/:id" ,
            component : ProjectDetailView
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
            path : "/admin/projects",
            component : AdminProjectListView
        },
        {
            path : "/admin/projects/new",
            component : ProjectCreateView
        },
        {
            path : "/admin/projects/:id/edit",
            component : ProjectEditView
        },
        {
            path : "/admin/techtags",
            component : TechTagManageView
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
})

export default router