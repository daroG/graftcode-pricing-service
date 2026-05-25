FROM gg-base:latest

WORKDIR /usr/app


COPY ./pyproject.toml /usr/app/
COPY ./README.md /usr/app/
COPY ./core/ /usr/app/src/core/
COPY ./order_service/ /usr/app/src/order_service/
COPY ./pricing_service/ /usr/app/src/pricing_service/


EXPOSE 80
EXPOSE 81
EXPOSE 90
EXPOSE 91
EXPOSE 9092

CMD ["gg", "--modules", "./src/"]
