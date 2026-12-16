import { ref } from "vue";

export const accessToken = ref(localStorage.getItem('access_token')|| '') 

export const currentUser = ref(JSON.parse(localStorage.getItem('user') || 'null'))

export const isAuthenticated = ref(!!accessToken.value)


export function login(token,user){
    accessToken.value = token
    currentUser.value = user
    isAuthenticated.value = true
    
    localStorage.setItem('access_token',token)
    localStorage.setItem('user', JSON.stringify(user))
}

export function logout(){
    accessToken.value = ''
    currentUser.value = null
    isAuthenticated.value = false

    localStorage.removeItem("access_token")
    localStorage.removeItem("user")
}