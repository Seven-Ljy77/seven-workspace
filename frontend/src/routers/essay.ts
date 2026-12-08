import EssayListView from "../views/EssayViews/EssayListView.vue";
import EssayDetailView from "../views/EssayViews/EssayDetailView.vue";
import AdminEssayListView from "../views/EssayViews/AdminEssayListView.vue";
import AdminEssayEditView from "../views/EssayViews/AdminEssayEditView.vue";
import AdminEssayPictureConfigView from "../views/EssayViews/AdminEssayPictureConfigView.vue";
import AdminEssayCreateView from "../views/EssayViews/AdminEssayCreateView.vue";

const routes = [
    {
        path : "/essays",
        component : EssayListView
    },
    {
        path : "/essays/:id",
        component : EssayDetailView
    },
    {
        path : "/admin/essays",
        component : AdminEssayListView
    },
    {
        path : "/admin/essays/:id",
        component : AdminEssayEditView
    },
    {
        path : "/admin/essays/:id/picture",
        component : AdminEssayPictureConfigView
    },
    {
        path : "/admin/essays/new",
        component : AdminEssayCreateView
    }
]

export default routes