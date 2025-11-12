# Next.Js (v16)

C'est un framework web qui fait tourner un serveur web qui sert a la fois une api et des pages web.
Cela permet d'ecrire le front et le back dans un monorepo, de dupliquer les types...
Tout ce passe dans le dossier `app`.

## Frontend

Une page web est toujours definie par un fichier `page.tsx`. Son URL depend de sa position dans le dossier app
Si on a une page deinie par `app/login/page.tsx` alors elle sera accessible a http://mon-site.com/login
Une page web est développée avec React.js en Typescript

Le style se fait en tailwindcss (V4) dans 99% des cas. On evite tant qu'on peut le inline style
Une librairie d'icon est installée: lucide-react

Pour des requetes API qui n'entrainent pas de redirection de page
on definie un hook `@tanstack/react-query` dans le dossier `hooks` pour cacher au maximum la data et pouvoir redeclancher des requetes quand il le faut


### Convention propre au projet

- nom de fichier en kebab-case
- nom de composant React en PascalCase
- les composants d'UI se trouvent dans /Components/ui
- on evite de refaire des composants d'ui a la main, on utilise plutot [shadcn](https://ui.shadcn.com/docs/components)
- centralisation de la definition des types dans `app/types/*.ts`
- on entoure toujours une page du composant <Page> de `Components/page-layout.tsx` 


## Backend

Une route API est toujours definie par un fichier `route.ts`. Son URL depend de sa position dans le dossier app
Si on a une page deinie par `app/api/ping/route.ts` alors elle sera accessible a http://mon-site.com/api/ping
Pour faire une requete a la base de données postgresql on utilise Prisma.

### Convention propre au projet

- une route renvoie toujours un objet de ce type la `import { NextResponse } from "next/server"`;
- toujours utiliser le singleton prisma `import { prisma } from "@/prisma/client";`
    - en cas d'erreur du type (il n'existe pas ou pas encore généré): `npx prisma generate`
- acces au bucket s3 Minio: TODO

