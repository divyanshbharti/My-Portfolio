import { createContext, useContext, useState, type ReactNode } from "react";
type User={id:number;name:string;email:string}; type Auth={user:User|null;setSession:(token:string,user:User)=>void;logout:()=>void};
const Context=createContext<Auth|null>(null);
export function AuthProvider({children}:{children:ReactNode}) { const [user,setUser]=useState<User|null>(()=>JSON.parse(localStorage.getItem("collabspace_user")||"null")); const setSession=(value:string,current:User)=>{localStorage.setItem("collabspace_token",value);localStorage.setItem("collabspace_user",JSON.stringify(current));setUser(current)}; const logout=()=>{localStorage.removeItem("collabspace_token");localStorage.removeItem("collabspace_user");setUser(null)}; return <Context.Provider value={{user,setSession,logout}}>{children}</Context.Provider> }
export const useAuth=()=>{const value=useContext(Context);if(!value)throw new Error("AuthProvider required");return value};
