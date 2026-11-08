import ProjectListView from "../views/ProjectViews/ProjectListView.vue";
import ProjectDetailView from "../views/ProjectViews/ProjectDetailView.vue";
import AdminProjectListView from "../views/ProjectViews/AdminProjectListView.vue";
import ProjectCreateView from "../views/ProjectViews/ProjectCreateView.vue";
import AdminProjectEditView from "../views/ProjectViews/AdminProjectEditView.vue";
import TechTagManageView from "../views/ProjectViews/TechTagManageView.vue";

const routes = [
    {
        path : "/projects",
        component : ProjectListView
    },
    {
        path : "/projects/:id" ,
        component : ProjectDetailView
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
        component : AdminProjectEditView
    },
    {
        path : "/admin/techtags",
        component : TechTagManageView
    },
]

export default routes