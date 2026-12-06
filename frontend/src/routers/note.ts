import NoteListView from "../views/NoteViews/NoteListView.vue";
import NoteDetailView from "../views/NoteViews/NoteDetailView.vue";
import AdminNoteListView from "../views/NoteViews/AdminNoteListView.vue";
import AdminNoteEditView from "../views/NoteViews/AdminNoteEditView.vue";

const routes = [
    {
        path : "/notes",
        component : NoteListView
    },
    {
        path : "/notes/:id",
        component : NoteDetailView
    },
    {
        path : "/admin/notes",
        component : AdminNoteListView
    },
    {
        path : "/admin/notes/:id",
        component : AdminNoteEditView
    }
]

export default routes