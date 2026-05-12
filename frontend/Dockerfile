FROM nginx:alpine

COPY . /usr/share/nginx/html

# Custom nginx config to handle SPA-like routing if needed, 
# although here we are using .html files.
EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
