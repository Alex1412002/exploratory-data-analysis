# Tailwindcss V4

On utilise tailwindcss pour faire le style des composant react
La librairie fournie des classes predefinie pour accelerer le developpement du syle.
on applique ces classes dans le parametre `className` d'un composant html elementaire



## Concept
```jsx
// padding-x: 4rem, padding-y: 2rem, backgroundColor: "rouge clair"
<div className="px-4 py-2 bg-red-500">Hello World</div> 
```

## Styles conditionnels
Pour faire des styles sous certaines conditions, la fonction `cn` de `lib/utils.ts` est pratique
```jsx
<div
    className={cn(
        `px-2 py-1`,
        selected && "bg-slate-100/10"
    )}
>
    {children}
</div>
```

##  Styles sur mesure
On peut égalemment definir nos propre variente de style directement qui seront ajoutées aux classes prédéfinie a la compilation
```jsx
<div className="px-[12px] py-[6px] bg-[#ffffff]">Hello World</div> 
```

La compilation ne regarde que les contenus des champs className, cela signifie que tout ce qui n'est pas une classe predefinie de tailwind doit etre hardcodé dans ces champs la
```jsx
color = "#efefef"
// ...
<div className={`bg-[${color}]`}>Ne fonctionne pas</div>
```

```jsx
color = "red-500"
<div className={`bg-${color}`}>fonctionne car bg-red-500 est une classe prédefinie</div>
```

on peut contourner ce probleme en definissant ces styles dans `app/globals.css`
on definie une variable avec `--myvar: #fefefe`
```jsx
<div className="bg-myvar text-myvar">custom var</div>
```
