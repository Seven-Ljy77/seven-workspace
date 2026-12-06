import NoteListView from "../views/NoteViews/NoteListView.vue";
import NoteDetailView from "../views/NoteViews/NoteDetailView.vue";

const routes = [
    {
        path : "/notes",
        component : NoteListView
    },
    {
        path : "/notes/:id",
        component : NoteDetailView
    }
]

export default routes