FROM python:3.13-slim

WORKDIR /services

COPY dist/ .

CMD ["python3" , "-m" , "http.server" , "5173"]