FROM gg-base:latest

WORKDIR /usr/app


COPY ./pyproject.toml /usr/app/
COPY ./README.md /usr/app/
COPY ./src/ /usr/app/src/


EXPOSE 80
EXPOSE 81
EXPOSE 90
EXPOSE 91
EXPOSE 9092

CMD ["gg", "--modules", "./src/"]
